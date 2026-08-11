# Contributing

Thank you for helping make AI evaluations easier to inspect and reproduce.

## Ground rules

- Keep the runtime dependency-free unless a dependency solves a documented,
  substantial problem.
- Add tests for new criterion types and validation behavior.
- Use anonymized, synthetic examples. Do not add private prompts, customer data,
  API keys, or confidential model outputs.
- Do not submit vendor rankings, promotional comparison tables, fabricated
  results, or claims that this toolkit scientifically validates a system.
- Disclose relevant employment, sponsorship, or vendor relationships in any
  contributed methodology or result description.
- Separate measured facts from interpretation and document collection settings.

## Development setup

Python 3.10 or newer is required. No third-party test runner is needed:

```bash
$env:PYTHONPATH = "src"  # PowerShell
python -m unittest discover -s tests -v
```

On macOS or Linux, use `PYTHONPATH=src` before the test command.

## Pull requests

Keep each pull request focused. Explain the problem, the compatibility impact,
and how you tested the change. If the JSON format changes, update the schema,
format documentation, examples, and validation tests together.

By contributing, you agree that your contribution is licensed under the MIT
License included in this repository.
