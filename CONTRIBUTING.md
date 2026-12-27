# Contributing

Synthetic data only. Never contribute real patient data or PHI.

## Checks

```bash
python3 src/make_data.py && python3 src/evaluate.py && python3 run_tests.py
python3 src/evaluate_llm.py   # dry-run, no spend
```

## Rules of the packet

- Every behaviour change needs a regression test named for its failure mode.
- Candidate codes are never final and are suppressed for negated, family, and
  historical findings.
- Metric changes must update the definitions in `reports/latest.md` generation
  and be reported with their reviewer-burden cost.
- Gold-label changes need a written rationale; do not tune gold to hide a
  failure.
