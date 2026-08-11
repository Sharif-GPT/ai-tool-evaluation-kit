"""Report rendering for evaluation results."""

from __future__ import annotations

import json
from typing import Any


def render_json(result: dict[str, Any]) -> str:
    """Render a stable, human-readable JSON report."""

    return json.dumps(result, ensure_ascii=False, indent=2, sort_keys=False) + "\n"


def render_markdown(result: dict[str, Any]) -> str:
    """Render an evaluation result as a compact Markdown report."""

    suite = result["suite"]
    summary = result["summary"]
    status = "PASS" if summary["passed"] else "FAIL"
    lines = [
        f"# {suite['name']}",
        "",
        f"**Run status:** {status}",
        f"**Aggregate score:** {summary['aggregate_score']:.2f}/100",
        f"**Threshold:** {summary['pass_threshold']:.2f}/100",
        f"**Cases:** {summary['passed_cases']} passed, {summary['failed_cases']} failed",
        "",
        "> " + result["interpretation_note"],
        "",
    ]

    for case in result["case_results"]:
        case_status = "PASS" if case["passed"] else "FAIL"
        lines.extend(
            [
                f"## {case['id']}: {case_status} ({case['score']:.2f}/100)",
                "",
                case["purpose"],
                "",
                "| Criterion | Type | Earned | Result | Detail |",
                "| --- | --- | ---: | --- | --- |",
            ]
        )
        for criterion in case["criteria"]:
            criterion_status = "pass" if criterion["passed"] else "not full credit"
            detail = criterion["detail"].replace("|", "\\|").replace("\n", " ")
            lines.append(
                f"| `{criterion['id']}` | `{criterion['type']}` | "
                f"{criterion['earned_weight']:.2f}/{criterion['weight']:.2f} | "
                f"{criterion_status} | {detail} |"
            )
            if criterion.get("reviewer_note"):
                note = criterion["reviewer_note"].replace("\n", " ")
                lines.append(f"\nReviewer note for `{criterion['id']}`: {note}")
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"
