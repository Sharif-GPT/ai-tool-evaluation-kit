from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_tool_evaluation_kit.evaluator import evaluate_suite


def make_suite(criteria: list[dict], threshold: float = 70) -> dict:
    return {
        "schema_version": "1.0",
        "suite": {
            "id": "test-suite",
            "name": "Test suite",
            "description": "A suite used by unit tests.",
            "pass_threshold": threshold,
        },
        "cases": [
            {
                "id": "case-one",
                "prompt": "Test prompt",
                "purpose": "Exercises scoring.",
                "criteria": criteria,
            }
        ],
    }


def make_responses(output: str, manual_scores: dict | None = None) -> dict:
    response = {"case_id": "case-one", "output": output}
    if manual_scores is not None:
        response["manual_scores"] = manual_scores
    return {"schema_version": "1.0", "responses": [response]}


class EvaluatorTests(unittest.TestCase):
    def test_weighted_automated_criteria(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "required",
                    "description": "Required phrase",
                    "type": "contains_all",
                    "weight": 2,
                    "values": ["alpha", "BETA"],
                },
                {
                    "id": "prohibited",
                    "description": "No prohibited phrase",
                    "type": "contains_none",
                    "weight": 1,
                    "values": ["guaranteed"],
                },
                {
                    "id": "short",
                    "description": "Short output",
                    "type": "max_words",
                    "weight": 1,
                    "value": 2,
                },
            ]
        )
        result = evaluate_suite(suite, make_responses("Alpha beta has three words"))
        self.assertEqual(result["case_results"][0]["score"], 75.0)
        self.assertTrue(result["summary"]["passed"])

    def test_manual_score_is_prorated(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "clarity",
                    "description": "Human clarity review",
                    "type": "manual",
                    "weight": 4,
                    "max_score": 5,
                }
            ],
            threshold=80,
        )
        responses = make_responses(
            "A response.",
            {"clarity": {"score": 4, "note": "Clear, with room to improve."}},
        )
        result = evaluate_suite(suite, responses)
        criterion = result["case_results"][0]["criteria"][0]
        self.assertEqual(result["case_results"][0]["score"], 80.0)
        self.assertEqual(criterion["reviewer_note"], "Clear, with room to improve.")
        self.assertFalse(criterion["passed"])
        self.assertTrue(result["summary"]["passed"])

    def test_regex_and_exact_match_respect_case_sensitivity(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "pattern",
                    "description": "Matches an ID",
                    "type": "regex",
                    "weight": 1,
                    "pattern": "ticket-[0-9]+",
                },
                {
                    "id": "exact",
                    "description": "Exact case-insensitive text",
                    "type": "exact_match",
                    "weight": 1,
                    "value": "TICKET-42",
                },
            ]
        )
        result = evaluate_suite(suite, make_responses("ticket-42"))
        self.assertEqual(result["summary"]["aggregate_score"], 100.0)

    def test_threshold_comparison_uses_unrounded_score(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "passes",
                    "description": "A passing check",
                    "type": "contains_all",
                    "weight": 2,
                    "values": ["present"],
                },
                {
                    "id": "fails",
                    "description": "A failing check",
                    "type": "contains_all",
                    "weight": 1,
                    "values": ["absent"],
                },
            ],
            threshold=66.67,
        )

        result = evaluate_suite(suite, make_responses("present"))

        self.assertEqual(result["summary"]["aggregate_score"], 66.67)
        self.assertFalse(result["summary"]["passed"])
        self.assertFalse(result["case_results"][0]["passed"])


if __name__ == "__main__":
    unittest.main()
