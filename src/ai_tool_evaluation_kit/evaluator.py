"""Deterministic and human-assisted criterion evaluation."""

from __future__ import annotations

import re
from typing import Any

from .validation import read_manual_score, validate_case_suite, validate_responses

WORD_PATTERN = re.compile(r"\b[\w'-]+\b", flags=re.UNICODE)


def _comparison_text(value: str, case_sensitive: bool) -> str:
    return value if case_sensitive else value.casefold()


def _evaluate_criterion(
    output: str,
    criterion: dict[str, Any],
    manual_scores: dict[str, Any],
) -> dict[str, Any]:
    criterion_type = criterion["type"]
    weight = float(criterion["weight"])
    case_sensitive = criterion.get("case_sensitive", False)
    comparable_output = _comparison_text(output, case_sensitive)
    passed: bool
    detail: str
    earned: float
    note: str | None = None

    if criterion_type in {"contains_all", "contains_any", "contains_none"}:
        values = criterion["values"]
        comparable_values = [
            _comparison_text(value, case_sensitive) for value in values
        ]
        present = [value in comparable_output for value in comparable_values]
        if criterion_type == "contains_all":
            passed = all(present)
            missing = [value for value, found in zip(values, present) if not found]
            detail = "all required values found" if passed else f"missing: {missing!r}"
        elif criterion_type == "contains_any":
            passed = any(present)
            detail = "at least one accepted value found" if passed else "no accepted value found"
        else:
            passed = not any(present)
            found_values = [value for value, found in zip(values, present) if found]
            detail = "no prohibited values found" if passed else f"found: {found_values!r}"
        earned = weight if passed else 0.0
    elif criterion_type == "exact_match":
        expected = _comparison_text(criterion["value"].strip(), case_sensitive)
        passed = comparable_output.strip() == expected
        detail = "exact match" if passed else "response differs from expected value"
        earned = weight if passed else 0.0
    elif criterion_type == "regex":
        flags = 0 if case_sensitive else re.IGNORECASE
        passed = re.search(criterion["pattern"], output, flags=flags) is not None
        detail = "pattern matched" if passed else "pattern did not match"
        earned = weight if passed else 0.0
    elif criterion_type in {"max_words", "min_words"}:
        word_count = len(WORD_PATTERN.findall(output))
        limit = criterion["value"]
        if criterion_type == "max_words":
            passed = word_count <= limit
            detail = f"{word_count} words; maximum {limit}"
        else:
            passed = word_count >= limit
            detail = f"{word_count} words; minimum {limit}"
        earned = weight if passed else 0.0
    elif criterion_type == "manual":
        score, note = read_manual_score(manual_scores[criterion["id"]])
        max_score = criterion["max_score"]
        fraction = score / max_score
        earned = fraction * weight
        passed = score == max_score
        detail = f"reviewer score {score:g}/{max_score}"
    else:  # Defensive: validation should make this branch unreachable.
        raise RuntimeError(f"unsupported criterion type: {criterion_type}")

    result: dict[str, Any] = {
        "id": criterion["id"],
        "description": criterion["description"],
        "type": criterion_type,
        "passed": passed,
        "weight": weight,
        "earned_weight": round(earned, 8),
        "detail": detail,
    }
    if note is not None:
        result["reviewer_note"] = note
    return result


def evaluate_suite(
    case_suite: dict[str, Any], responses: dict[str, Any]
) -> dict[str, Any]:
    """Validate and score a response document against a case suite."""

    validate_case_suite(case_suite)
    validate_responses(responses, case_suite)

    response_by_id = {
        response["case_id"]: response for response in responses["responses"]
    }
    threshold = float(case_suite["suite"]["pass_threshold"])
    case_results: list[dict[str, Any]] = []
    raw_case_scores: list[float] = []

    for case in case_suite["cases"]:
        response = response_by_id[case["id"]]
        manual_scores = response.get("manual_scores", {})
        criteria = [
            _evaluate_criterion(response["output"], criterion, manual_scores)
            for criterion in case["criteria"]
        ]
        total_weight = sum(item["weight"] for item in criteria)
        earned_weight = sum(item["earned_weight"] for item in criteria)
        score = 100.0 * earned_weight / total_weight
        raw_case_scores.append(score)
        case_results.append(
            {
                "id": case["id"],
                "purpose": case["purpose"],
                "score": round(score, 2),
                "passed": score >= threshold,
                "criteria": criteria,
            }
        )

    aggregate = sum(raw_case_scores) / len(raw_case_scores)
    passed_cases = sum(1 for item in case_results if item["passed"])
    return {
        "schema_version": "1.0",
        "suite": dict(case_suite["suite"]),
        "run": dict(responses.get("run", {})),
        "summary": {
            "aggregate_score": round(aggregate, 2),
            "pass_threshold": threshold,
            "passed": aggregate >= threshold,
            "case_count": len(case_results),
            "passed_cases": passed_cases,
            "failed_cases": len(case_results) - passed_cases,
        },
        "case_results": case_results,
        "interpretation_note": (
            "Scores apply only to these saved responses and declared criteria; "
            "they are not scientific validation or a general vendor ranking."
        ),
    }
