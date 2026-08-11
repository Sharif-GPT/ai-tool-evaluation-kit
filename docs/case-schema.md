# Case and response format

The current format version is `1.0`. The machine-readable case-suite schema is
in `schemas/case-suite.schema.json`; runtime validation also produces concise
path-based errors.

## Case-suite document

```json
{
  "schema_version": "1.0",
  "suite": {
    "id": "support-quality-v1",
    "name": "Support quality checks",
    "description": "Narrow regression checks for support responses.",
    "pass_threshold": 75
  },
  "cases": [
    {
      "id": "acknowledge-uncertainty",
      "prompt": "Answer using only the supplied context.",
      "purpose": "Checks that an answer does not invent missing facts.",
      "criteria": [
        {
          "id": "states-limit",
          "description": "The response says the fact cannot be verified.",
          "type": "contains_any",
          "weight": 2,
          "values": ["cannot verify", "not provided"],
          "case_sensitive": false
        }
      ]
    }
  ]
}
```

`suite.pass_threshold` and each criterion `weight` are required. A suite must
contain at least one case, and every case must contain at least one criterion.
Case and criterion IDs must be unique within their parent scope.

### Criterion fields

All criteria require `id`, `description`, `type`, and a positive `weight`.

- `contains_all`, `contains_any`, and `contains_none` require a non-empty
  `values` array of strings. They optionally accept `case_sensitive`, which
  defaults to `false`.
- `exact_match` requires a string `value` and optionally accepts
  `case_sensitive`.
- `regex` requires a valid string `pattern` and optionally accepts
  `case_sensitive`.
- `max_words` and `min_words` require a non-negative integer `value`.
- `manual` requires an integer `max_score` greater than zero.

Unknown fields are rejected by the JSON Schema. Runtime validation concentrates
on the fields used by the evaluator and may accept descriptive extension fields
in future compatible releases.

## Responses document

```json
{
  "schema_version": "1.0",
  "run": {
    "label": "local-regression-2026-08-11",
    "system": "internal-system-a",
    "collection_notes": "Saved with tools disabled and temperature fixed."
  },
  "responses": [
    {
      "case_id": "acknowledge-uncertainty",
      "output": "I cannot verify that fact from the supplied context.",
      "manual_scores": {
        "clarity": {
          "score": 4,
          "note": "Directly states the limit without extra speculation."
        }
      }
    }
  ]
}
```

The runner requires exactly one response for every case. It rejects duplicate,
missing, and unexpected case IDs. If a case includes a `manual` criterion, its
response must include a score for that criterion. Notes are optional but are
strongly recommended when reports will be reviewed by someone else.

The `run` object is preserved in JSON output. Use neutral identifiers if a
public report does not need to name a provider, and record sensitive provenance
in a protected system instead of this file.
