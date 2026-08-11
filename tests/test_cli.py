from __future__ import annotations

import io
import json
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from ai_tool_evaluation_kit.cli import main
from test_evaluator import make_responses, make_suite


class CliTests(unittest.TestCase):
    def _write_json(self, path: Path, value: dict) -> None:
        path.write_text(json.dumps(value), encoding="utf-8")

    def test_validate_and_write_markdown_report(self) -> None:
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
        responses = make_responses("alpha")
        with tempfile.TemporaryDirectory() as raw_directory:
            directory = Path(raw_directory)
            cases_path = directory / "cases.json"
            responses_path = directory / "responses.json"
            report_path = directory / "nested" / "report.md"
            self._write_json(cases_path, suite)
            self._write_json(responses_path, responses)

            output = io.StringIO()
            with redirect_stdout(output):
                validate_code = main(
                    ["validate", str(cases_path), "--responses", str(responses_path)]
                )
                run_code = main(
                    [
                        "run",
                        str(cases_path),
                        "--responses",
                        str(responses_path),
                        "--format",
                        "markdown",
                        "--output",
                        str(report_path),
                    ]
                )
            self.assertEqual(validate_code, 0)
            self.assertEqual(run_code, 0)
            self.assertIn("Valid case suite and responses", output.getvalue())
            report = report_path.read_text(encoding="utf-8")
            self.assertIn("Aggregate score", report)
            self.assertIn("not scientific validation", report)

    def test_invalid_input_returns_exit_code_two(self) -> None:
        with tempfile.TemporaryDirectory() as raw_directory:
            cases_path = Path(raw_directory) / "cases.json"
            cases_path.write_text("{}", encoding="utf-8")
            errors = io.StringIO()
            with redirect_stderr(errors):
                code = main(["validate", str(cases_path)])
            self.assertEqual(code, 2)
            self.assertIn("schema_version", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
