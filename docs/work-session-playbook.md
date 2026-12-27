# Work-session playbook

How to approach an unseen invented-document extraction exercise without
overclaiming.

1. **Schema before extraction.** Condition, status, certainty, experiencer,
   evidence span, candidate with specificity gaps, reviewer action,
   abstention reason, versions. Mentions are not final codes.
2. **Assertion dimensions separately.** Negation, temporality, experiencer,
   and certainty fail independently; test each one.
3. **Evidence or abstain.** Verbatim spans with offsets, verified
   deterministically. Missing or conflicting evidence routes to review with a
   named reason.
4. **Measure what reviewers feel.** Precision/recall plus status accuracy,
   unsupported auto-accepts, abstention recall, and burden items per
   document. Define every metric before quoting it.
5. **Variance protocol.** Freeze model, prompt, and settings; repeat runs;
   report flip rate by presence, status, and evidence; route unstable items
   to review. Deterministic repeatability proves nothing about a model.
6. **False positive drill.** Reproduce, name the failure mode, add a rule and
   a regression test, report the metric and burden delta.
7. **Cost drill.** Narrow context to minimum-necessary sections, cache stable
   prefixes, triage with a cheaper pass, and measure the accuracy delta per
   dollar before claiming savings. Cost per document and p50/p95 latency are
   reported beside accuracy, never instead of it.
8. **State uncertainty.** Synthetic results, unmeasured paths, and domain
   gaps are said out loud, with the next measurement that would close them.
