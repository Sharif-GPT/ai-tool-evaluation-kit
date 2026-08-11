# AI Tool Evaluation Kit

**Project site:** https://sharif-gpt.github.io/ai-tool-evaluation-kit/

A small, offline Python CLI for scoring saved AI outputs against explicit JSON
criteria. It is intended for repeatable internal checks, regression exercises,
and methodology discussions—not for declaring a universal “best” model.

The kit deliberately does **not** call model APIs. You collect responses using
your own approved process, record their provenance, and then score them locally.
That separation makes each evaluation easier to inspect and rerun.

## What this repository provides

- A versioned JSON format for evaluation cases and saved responses.
- Deterministic checks for required text, prohibited text, exact matches,
  regular expressions, and word-count limits.
- Optional human-scored criteria with an explicit scale and reviewer note.
- Weighted per-case scores and an aggregate score.
- JSON and Markdown reports suitable for code review or an audit trail.
- No runtime dependencies beyond Python 3.10 or newer.

## Important limitations

Scores are only meaningful within the declared suite, criteria, response-
collection process, and reviewer instructions. They are not scientific
validation, safety certification, or evidence that one vendor is generally
better than another. Small prompt changes, sampling settings, model versions,
reviewer judgment, and collection timing can all affect outcomes.

The included responses are hand-written examples used to demonstrate the CLI.
They are not responses collected from a real AI vendor and must not be cited as
benchmark results.

## Quick start

Clone the repository and make the `src` directory importable, then run the
example directly from the source tree:

```powershell
$env:PYTHONPATH = "src"
python -m ai_tool_evaluation_kit validate examples/cases.json `
  --responses examples/responses.json

python -m ai_tool_evaluation_kit run examples/cases.json `
  --responses examples/responses.json `
  --format markdown
```

On macOS or Linux, set the same path for each command with
`PYTHONPATH=src`. Alternatively, install the project in an isolated environment:

```bash
python -m venv .venv
# Activate .venv using the command for your shell.
python -m pip install -e .
ai-eval-kit run examples/cases.json \
  --responses examples/responses.json \
  --output reports/example.md
```

Run the dependency-free test suite with:

```bash
python -m unittest discover -s tests -v
```

## Evaluation workflow

1. Define prompts and criteria in a case-suite JSON file.
2. Freeze relevant generation settings outside this kit: system instructions,
   model/version identifier, temperature, tool access, and collection date.
3. Collect one output per case and save it in a responses JSON file.
4. Add human scores only after reviewers have read the rubric.
5. Validate both files.
6. Generate a report and review failures at the criterion level.
7. Keep the original files with the report so another person can reproduce the
   arithmetic.

The runner rejects missing and unexpected case IDs. This helps prevent a report
from silently omitting a difficult case.

## Supported criterion types

| Type | Meaning |
| --- | --- |
| `contains_all` | Every declared string must occur in the response. |
| `contains_any` | At least one declared string must occur. |
| `contains_none` | None of the declared strings may occur. |
| `exact_match` | The stripped response must equal the declared value. |
| `regex` | The regular expression must match the response. |
| `max_words` | The response must contain no more than the limit. |
| `min_words` | The response must contain at least the limit. |
| `manual` | A reviewer supplies a score on the declared scale. |

Automated checks award all or none of their criterion weight. Manual scores are
prorated: a score of 4 on a 5-point scale earns 80% of that criterion's weight.
See [the scoring rubric](docs/scoring-rubric.md) and
[the case format](docs/case-schema.md) before interpreting a report.

## Exit codes

- `0`: validation succeeded, or a run completed and met the suite threshold.
- `1`: a run completed but its aggregate score was below the threshold.
- `2`: an input, validation, or filesystem error prevented the run.

## Privacy and safety

The CLI makes no network requests. Reports can still expose information from
case names, criteria, or reviewer notes, so inspect them before publishing.
Regular expressions come from the suite file and should be treated as trusted
input; see [SECURITY.md](SECURITY.md).

## Project independence

This open methodology resource is maintained by
[SharifGPT](https://sharifgpt.com/), a Persian-language service for comparing
AI-tool subscription options. The repository is independently maintained and
is not sponsored, endorsed by, or affiliated with any AI model or tool vendor.

## License and contributions

The project is available under the MIT License. Contributions that improve
clarity, reproducibility, validation, or test coverage are welcome; please read
[CONTRIBUTING.md](CONTRIBUTING.md).
