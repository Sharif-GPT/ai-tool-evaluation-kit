"""Input loading and validation for evaluation case and response files."""

from __future__ import annotations

import json
import math
import re
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "1.0"
MAX_INPUT_BYTES = 10 * 1024 * 1024
CRITERION_TYPES = {
    "contains_all",
    "contains_any",
    "contains_none",
    "exact_match",
    "regex",
    "max_words",
    "min_words",
    "manual",
}


class ValidationError(ValueError):
    """Raised when an evaluation document does not match the supported format."""


def load_json(path: str | Path) -> dict[str, Any]:
    """Load a JSON object from *path*, with a conservative input-size limit."""

    source = Path(path)
    size = source.stat().st_size
    if size > MAX_INPUT_BYTES:
        raise ValidationError(
            f"{source}: input is {size} bytes; the maximum is {MAX_INPUT_BYTES} bytes"
        )
    try:
        def reject_nonstandard_constant(constant: str) -> None:
            raise ValidationError(
                f"{source}: non-standard JSON numeric constant {constant!r} is not allowed"
            )

        value = json.loads(
            source.read_text(encoding="utf-8"),
            parse_constant=reject_nonstandard_constant,
        )
    except UnicodeDecodeError as exc:
        raise ValidationError(f"{source}: input must be UTF-8") from exc
    except json.JSONDecodeError as exc:
        raise ValidationError(
            f"{source}:{exc.lineno}:{exc.colno}: invalid JSON: {exc.msg}"
        ) from exc
    if not isinstance(value, dict):
        raise ValidationError(f"{source}: top-level value must be an object")
    return value


def _require_object(value: Any, path: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValidationError(f"{path} must be an object")
    return value


def _require_list(value: Any, path: str) -> list[Any]:
    if not isinstance(value, list):
        raise ValidationError(f"{path} must be an array")
    return value


def _require_string(value: Any, path: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValidationError(f"{path} must be a non-empty string")
    return value


def _require_number(value: Any, path: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise ValidationError(f"{path} must be a number")
    number = float(value)
    if not math.isfinite(number):
        raise ValidationError(f"{path} must be a finite number")
    return number


def _validate_schema_version(document: dict[str, Any], path: str) -> None:
    if document.get("schema_version") != SCHEMA_VERSION:
        raise ValidationError(
            f"{path}.schema_version must be {SCHEMA_VERSION!r}"
        )


def validate_case_suite(document: dict[str, Any]) -> None:
    """Validate a case-suite document or raise :class:`ValidationError`."""

    _validate_schema_version(document, "case_suite")
    suite = _require_object(document.get("suite"), "case_suite.suite")
    _require_string(suite.get("id"), "case_suite.suite.id")
    _require_string(suite.get("name"), "case_suite.suite.name")
    _require_string(suite.get("description"), "case_suite.suite.description")
    threshold = _require_number(
        suite.get("pass_threshold"), "case_suite.suite.pass_threshold"
    )
    if not 0 <= threshold <= 100:
        raise ValidationError("case_suite.suite.pass_threshold must be between 0 and 100")

    cases = _require_list(document.get("cases"), "case_suite.cases")
    if not cases:
        raise ValidationError("case_suite.cases must contain at least one case")

    case_ids: set[str] = set()
    for case_index, raw_case in enumerate(cases):
        case_path = f"case_suite.cases[{case_index}]"
        case = _require_object(raw_case, case_path)
        case_id = _require_string(case.get("id"), f"{case_path}.id")
        if case_id in case_ids:
            raise ValidationError(f"{case_path}.id duplicates case ID {case_id!r}")
        case_ids.add(case_id)
        _require_string(case.get("prompt"), f"{case_path}.prompt")
        _require_string(case.get("purpose"), f"{case_path}.purpose")

        criteria = _require_list(case.get("criteria"), f"{case_path}.criteria")
        if not criteria:
            raise ValidationError(f"{case_path}.criteria must not be empty")
        criterion_ids: set[str] = set()
        for criterion_index, raw_criterion in enumerate(criteria):
            criterion_path = f"{case_path}.criteria[{criterion_index}]"
            criterion = _require_object(raw_criterion, criterion_path)
            criterion_id = _require_string(
                criterion.get("id"), f"{criterion_path}.id"
            )
            if criterion_id in criterion_ids:
                raise ValidationError(
                    f"{criterion_path}.id duplicates criterion ID {criterion_id!r}"
                )
            criterion_ids.add(criterion_id)
            _require_string(
                criterion.get("description"), f"{criterion_path}.description"
            )
            criterion_type = _require_string(
                criterion.get("type"), f"{criterion_path}.type"
            )
            if criterion_type not in CRITERION_TYPES:
                raise ValidationError(
                    f"{criterion_path}.type must be one of "
                    + ", ".join(sorted(CRITERION_TYPES))
                )
            weight = _require_number(
                criterion.get("weight"), f"{criterion_path}.weight"
            )
            if weight <= 0:
                raise ValidationError(f"{criterion_path}.weight must be greater than zero")

            case_sensitive = criterion.get("case_sensitive", False)
            if not isinstance(case_sensitive, bool):
                raise ValidationError(f"{criterion_path}.case_sensitive must be boolean")

            if criterion_type in {"contains_all", "contains_any", "contains_none"}:
                values = _require_list(
                    criterion.get("values"), f"{criterion_path}.values"
                )
                if not values:
                    raise ValidationError(f"{criterion_path}.values must not be empty")
                for value_index, value in enumerate(values):
                    _require_string(value, f"{criterion_path}.values[{value_index}]")
            elif criterion_type == "exact_match":
                if not isinstance(criterion.get("value"), str):
                    raise ValidationError(f"{criterion_path}.value must be a string")
            elif criterion_type == "regex":
                pattern = _require_string(
                    criterion.get("pattern"), f"{criterion_path}.pattern"
                )
                try:
                    re.compile(pattern)
                except re.error as exc:
                    raise ValidationError(
                        f"{criterion_path}.pattern is not valid: {exc}"
                    ) from exc
            elif criterion_type in {"max_words", "min_words"}:
                value = criterion.get("value")
                if isinstance(value, bool) or not isinstance(value, int) or value < 0:
                    raise ValidationError(
                        f"{criterion_path}.value must be a non-negative integer"
                    )
            elif criterion_type == "manual":
                max_score = criterion.get("max_score")
                if (
                    isinstance(max_score, bool)
                    or not isinstance(max_score, int)
                    or max_score <= 0
                ):
                    raise ValidationError(
                        f"{criterion_path}.max_score must be a positive integer"
                    )


def _manual_value(raw_score: Any, path: str) -> tuple[float, str | None]:
    note: str | None = None
    if isinstance(raw_score, dict):
        score = raw_score.get("score")
        raw_note = raw_score.get("note")
        if raw_note is not None and not isinstance(raw_note, str):
            raise ValidationError(f"{path}.note must be a string")
        note = raw_note
    else:
        score = raw_score
    numeric_score = _require_number(score, f"{path}.score")
    return numeric_score, note


def validate_responses(
    document: dict[str, Any], case_suite: dict[str, Any]
) -> None:
    """Validate responses against an already validated case suite."""

    _validate_schema_version(document, "responses")
    if "run" in document:
        _require_object(document["run"], "responses.run")
    responses = _require_list(document.get("responses"), "responses.responses")

    cases_by_id = {case["id"]: case for case in case_suite["cases"]}
    seen_ids: set[str] = set()
    for response_index, raw_response in enumerate(responses):
        response_path = f"responses.responses[{response_index}]"
        response = _require_object(raw_response, response_path)
        case_id = _require_string(response.get("case_id"), f"{response_path}.case_id")
        if case_id in seen_ids:
            raise ValidationError(f"{response_path}.case_id duplicates {case_id!r}")
        seen_ids.add(case_id)
        if case_id not in cases_by_id:
            raise ValidationError(f"{response_path}.case_id is unexpected: {case_id!r}")
        if not isinstance(response.get("output"), str):
            raise ValidationError(f"{response_path}.output must be a string")
        manual_scores = response.get("manual_scores", {})
        manual_scores = _require_object(manual_scores, f"{response_path}.manual_scores")

        manual_criteria = {
            criterion["id"]: criterion
            for criterion in cases_by_id[case_id]["criteria"]
            if criterion["type"] == "manual"
        }
        unexpected_manual = set(manual_scores) - set(manual_criteria)
        if unexpected_manual:
            names = ", ".join(sorted(repr(item) for item in unexpected_manual))
            raise ValidationError(
                f"{response_path}.manual_scores contains unexpected criteria: {names}"
            )
        for criterion_id, criterion in manual_criteria.items():
            if criterion_id not in manual_scores:
                raise ValidationError(
                    f"{response_path}.manual_scores is missing {criterion_id!r}"
                )
            score, _ = _manual_value(
                manual_scores[criterion_id],
                f"{response_path}.manual_scores.{criterion_id}",
            )
            if not 0 <= score <= criterion["max_score"]:
                raise ValidationError(
                    f"{response_path}.manual_scores.{criterion_id}.score must be "
                    f"between 0 and {criterion['max_score']}"
                )

    missing_ids = set(cases_by_id) - seen_ids
    if missing_ids:
        names = ", ".join(sorted(repr(item) for item in missing_ids))
        raise ValidationError(f"responses.responses is missing case IDs: {names}")


def read_manual_score(raw_score: Any) -> tuple[float, str | None]:
    """Return a validated manual score and optional note for evaluation."""

    return _manual_value(raw_score, "manual_score")
