"""Command-line interface for the AI Tool Evaluation Kit."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path
from typing import Sequence

from .evaluator import evaluate_suite
from .reporting import render_json, render_markdown
from .validation import ValidationError, load_json, validate_case_suite, validate_responses


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="ai-eval-kit",
        description="Validate and score saved AI responses against explicit JSON criteria.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate_parser = subparsers.add_parser(
        "validate", help="Validate a case suite and, optionally, its responses."
    )
    validate_parser.add_argument("cases", help="Path to the case-suite JSON file.")
    validate_parser.add_argument(
        "--responses", help="Optional path to a responses JSON file."
    )

    run_parser = subparsers.add_parser(
        "run", help="Score a responses file against a case suite."
    )
    run_parser.add_argument("cases", help="Path to the case-suite JSON file.")
    run_parser.add_argument(
        "--responses", required=True, help="Path to the responses JSON file."
    )
    run_parser.add_argument(
        "--format",
        choices=("json", "markdown"),
        default="json",
        help="Report format (default: json).",
    )
    run_parser.add_argument("--output", help="Write the report to this path.")
    return parser


def _write_or_print(content: str, output: str | None) -> None:
    if output is None:
        print(content, end="")
        return
    destination = Path(output)
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_text(content, encoding="utf-8")
    print(f"Wrote report to {destination}")


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface and return a process exit code."""

    parser = _build_parser()
    args = parser.parse_args(argv)
    try:
        case_suite = load_json(args.cases)
        validate_case_suite(case_suite)
        if args.command == "validate":
            if args.responses:
                responses = load_json(args.responses)
                validate_responses(responses, case_suite)
                print("Valid case suite and responses.")
            else:
                print("Valid case suite.")
            return 0

        responses = load_json(args.responses)
        result = evaluate_suite(case_suite, responses)
        content = (
            render_markdown(result) if args.format == "markdown" else render_json(result)
        )
        _write_or_print(content, args.output)
        return 0 if result["summary"]["passed"] else 1
    except (OSError, ValidationError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
