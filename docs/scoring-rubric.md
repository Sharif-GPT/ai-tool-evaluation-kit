# Scoring rubric

This document explains the arithmetic and the interpretation boundaries of an
evaluation report.

## Criterion scores

Each criterion has a positive `weight`.

- Automated criteria pass or fail. A pass earns the full weight; a failure
  earns zero.
- Manual criteria earn `reviewer_score / max_score * weight`.

The report preserves criterion details so a reviewer can see why points were
awarded. Numeric precision is retained internally and displayed to two decimal
places.

## Case score

For a case with criteria `c1 ... cn`:

```text
case score = 100 * sum(earned criterion weights) / sum(criterion weights)
```

A case passes when its score is greater than or equal to the suite's
`pass_threshold`.

## Aggregate score

The aggregate is the arithmetic mean of all case percentages. Every case has
equal influence, regardless of the sum of its criterion weights:

```text
aggregate score = sum(case percentages) / number of cases
```

The run passes when the aggregate meets the suite threshold. A passing aggregate
does not mean every case passed; inspect the per-case status.

## Designing a defensible suite

1. State the narrow decision the suite is intended to support.
2. Avoid criteria that merely reward a preferred writing style unless style is
   part of the declared task.
3. Give safety- or requirement-critical criteria enough weight that unrelated
   strengths cannot hide their failure.
4. Use exact and substring rules only when wording is genuinely constrained.
5. Pilot manual criteria with more than one reviewer and record disagreement.
6. Freeze cases before collecting comparison outputs.
7. Report failed cases, collection conditions, exclusions, and limitations—not
   only the aggregate score.

## Interpretation boundaries

The score describes only the saved outputs evaluated by the declared suite. It
does not estimate general intelligence, future reliability, production safety,
or vendor quality. The toolkit has not been scientifically validated. It does
not correct for sampling variance, prompt leakage, reviewer bias, changing
models, or unequal generation settings.

For comparative work, disclose model/version identifiers, sampling settings,
system instructions, tool access, retry policy, collection time, and conflicts
of interest. Do not convert a small private suite into a broad vendor ranking.
