# Latest evaluation (synthetic only)

Gold labels are author synthetic expectations, not clinical truth. Candidate codes need reviewer confirmation.

| Metric | Value |
|---|---:|
| documents | 32 |
| findings | 37 |
| condition_tp | 28 |
| condition_fp | 5 |
| condition_fn | 0 |
| status_correct | 27 |
| status_expected | 28 |
| abstention_correct | 14 |
| abstention_expected | 14 |
| precision | 0.8485 |
| recall | 1.0 |
| f1 | 0.918 |
| status_accuracy | 0.9643 |
| evidence_validity | 1.0 |
| unsupported_active_rate | 0.0 |
| unsupported_count | 0 |
| abstention_recall | 1.0 |
| review_queue_items | 5 |
| review_items_per_document | 0.5625 |
| cost_per_document_usd | 0.0 |
| latency_ms_mean | 0.179 |
| latency_ms_p50 | 0.084 |
| latency_ms_p95 | 0.166 |

Reviewer burden: {'accept_candidate': 8, 'needs_review': 13, 'reject_candidate': 16} plus 5 GG/H&P queue items.

## How to read these numbers

- **precision_recall**: Condition-level, per document set match against single-expectation author gold. Extra true mentions not in gold count as false positives, so precision is a lower bound by design; mention-level and code-level accuracy are not measured.
- **status_accuracy**: Share of expected conditions whose expected status appears among findings for that condition.
- **evidence_validity**: Share of findings whose evidence_text exactly equals the source substring at the recorded offsets. This checks provenance integrity, not that the evidence clinically supports the status.
- **unsupported**: Gold-forbidden condition emitted as active and accept_candidate. Needs-review emissions are burden, not unsupported auto-accepts.
- **abstention_recall**: Document-level: among documents labelled expected_abstention, share with at least one needs_review finding or queue item. It does not measure over-abstention.
- **reviewer_burden**: Counts of accept_candidate / needs_review / reject_candidate rolled-up findings plus GG/H&P queue items. Not measured reviewer minutes.
- **cost_latency**: Deterministic baseline: no model call, so $0/document by construction; latency is local rule-engine time on synthetic one-line documents, not production latency.
- **repeated_runs**: Deterministic sanity check only. Zero flips are expected and are not evidence about any LLM.

## Observed failures
- syn-017 copy-forward heart failure: status miss vs gold (historical/negated emitted, unknown expected); routed to review, not auto-accepted.
- Extra condition mentions beyond the single gold expectation (syn-002 chest pain, syn-003 weakness, syn-004 father CKD, syn-023 cough/SOB) lower precision by design; gold is author expectation, not clinical truth.
- OCR 'metformln' is not normalized and no diabetes is inferred from medication alone; abstention preferred over inference.
- Candidate codes are illustrative mappings with specificity gaps, suppressed for negated/family/historical findings; code-level accuracy is not scored.
- Rule scores are uncalibrated ordering scores, not probabilities.
