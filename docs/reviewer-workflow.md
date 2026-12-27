# Reviewer workflow

The extractor proposes; evidence, rules, and reviewer rulings decide what
survives. Nothing in this packet assigns a final code.

## Queue semantics

Every rolled-up finding lands in exactly one bucket:

| Action | Meaning | Examples |
|---|---|---|
| `accept_candidate` | Patient-experiencer, active, evidence-backed, no conflict. Still a candidate: a reviewer confirms before any code is final. | Documented diabetes, COPD without exacerbation claim |
| `needs_review` | The system abstains and says why (`abstention_reason`). This is measured burden, not failure hidden as success. | Suspected infection, conflicting hypertension, medication-only insulin, ambiguous `MS`, vague primary, documentation gap |
| `reject_candidate` | Evidence shows the finding must not be promoted: negated, family history, historical, ruled out. Kept visible so the reviewer can audit the rejection. | Mother's diabetes, no pneumonia, stroke in 2019 |

Section GG and H&P items join the same queue: goal-versus-performance,
setup assistance, refused/not attempted, and "not documented" provenance gaps
are review items, never silently converted into performance scores or invented
note content.

## What a reviewer sees

Condition, status, certainty, experiencer, verbatim evidence with character
offsets and source section, contradicting evidence when present, candidate code
with named specificity gaps (or an explicit suppression reason), an
uncalibrated rule score for ordering, the rationale, and the abstention reason.
Duplicate mentions are rolled up into one item with every evidence span
retained, so burden counts decisions, not repetitions.

## The ruling-to-rule-to-test loop

When a reviewer overrules the system, the ruling compounds instead of
evaporating:

1. Name the failure mode (see [failure-cases.md](failure-cases.md)).
2. Add or adjust a deterministic rule.
3. Add a regression test that fails without the rule.
4. Re-run evaluation and record the metric delta, including burden cost.

Worked example from this packet: an earlier "pneumonia treated" mention was
auto-accepted even though a later note said resolved. Temporal reconciliation
now routes that pattern to `needs_review`
(`temporal_conflict_resolved_later`). Unsupported auto-accepts went from 1 to
0 and reviewer burden rose. That trade, safety priced in reviewer items, is
the point: a fix that hides its cost is not a fix.

## Burden accounting

Burden is reported as accept / needs-review / reject counts plus GG/H&P queue
items and review items per document. It is not measured reviewer minutes; that
requires timed reviewer studies on real packets. Any change that improves
accuracy by pushing work onto reviewers must show both numbers.
