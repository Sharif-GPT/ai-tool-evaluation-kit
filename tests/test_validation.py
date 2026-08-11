from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_tool_evaluation_kit.validation import (
    ValidationError,
    load_json,
    validate_case_suite,
    validate_responses,
)
from test_evaluator import make_responses, make_suite


class ValidationTests(unittest.TestCase):
    def test_rejects_invalid_regular_expression(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "bad-pattern",
                    "description": "Invalid test pattern",
                    "type": "regex",
                    "weight": 1,
                    "pattern": "([",
                }
            ]
        )
        with self.assertRaisesRegex(ValidationError, "pattern is not valid"):
            validate_case_suite(suite)

    def test_rejects_missing_response(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "required",
                    "description": "Required phrase",
                    "type": "contains_all",
                    "weight": 1,
                    "values": ["alpha"],
                }
            ]
        )
        responses = {"schema_version": "1.0", "responses": []}
        validate_case_suite(suite)
        with self.assertRaisesRegex(ValidationError, "missing case IDs"):
            validate_responses(responses, suite)

    def test_rejects_out_of_range_manual_score(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "quality",
                    "description": "Manual review",
                    "type": "manual",
                    "weight": 1,
                    "max_score": 5,
                }
            ]
        )
        responses = make_responses("Output", {"quality": {"score": 6}})
        validate_case_suite(suite)
        with self.assertRaisesRegex(ValidationError, "between 0 and 5"):
            validate_responses(responses, suite)

    def test_rejects_boolean_numeric_fields(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "required",
                    "description": "Required phrase",
                    "type": "contains_all",
                    "weight": True,
                    "values": ["alpha"],
                }
            ]
        )
        with self.assertRaisesRegex(ValidationError, "weight must be a number"):
            validate_case_suite(suite)

    def test_rejects_non_finite_numeric_fields(self) -> None:
        suite = make_suite(
            [
                {
                    "id": "invalid-weight",
                    "description": "Non-finite weight",
                    "type": "contains_all",
                    "weight": float("nan"),
                    "values": ["alpha"],
                }
            ]
        )
        with self.assertRaisesRegex(ValidationError, "finite number"):
            validate_case_suite(suite)

    def test_loader_rejects_non_standard_json_constants(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            path = Path(raw_directory) / "invalid.json"
            path.write_text('{"value": NaN}', encoding="utf-8")
            with self.assertRaisesRegex(ValidationError, "non-standard JSON"):
                load_json(path)


if __name__ == "__main__":
    unittest.main()
