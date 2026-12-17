# Evals

One folder per suite. Policy and method: `EVALS.md` in the factory plugin docs.

```
evals/<suite>/
  README.md        what is evaluated, the goal metric, pass^k or pass@k, owner
  cases/           one file per case: input, reference answer, tags (should / should-not)
  split.json       fixed random train/test split, recorded once
  rubric.md        checkable claims for LLM-judged suites, one per line, with hard-fail claims marked
  grader.*         programmatic grader, or the judge prompt and model (never the model under test)
  run.*            runner: cases × repeats × model, isolated per trial, writes one JSON line and one transcript per case
  baseline.json    score per dimension with confidence interval and measured noise, plus the commit it was measured on
  results/         run outputs (gitignored except the summary)
```

`make eval` runs each suite's regression cases and fails when a dimension falls below its baseline by more than its recorded noise. The `factory/` suite evaluates the factory's own agents against real tickets.
