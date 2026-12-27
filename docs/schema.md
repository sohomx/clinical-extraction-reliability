# Finding schema (v1.1)

One rolled-up finding per condition/status/action/experiencer per document.
Duplicate mentions collapse into `mention_count` with every span retained in
`evidence_spans`; the first span is mirrored in the top-level evidence fields.

| Field | Meaning |
|---|---|
| `document_id`, `finding_id` | Stable ids within the run |
| `condition` | Normalized condition label from the packet lexicon |
| `status` | `active`, `historical`, `resolved`, `suspected`, `ruled_out`, `family_history`, `negated`, `unknown` |
| `certainty` | `confirmed`, `possible`, `negated`, `unknown`. Suspected is never `confirmed` |
| `experiencer` | `patient` or `family`. Family findings are never resident diagnoses |
| `primary_candidate` | Primary/aftercare wording present and status active. A flag for the reviewer, not a primary-diagnosis determination |
| `evidence_text`, `evidence_start`, `evidence_end` | Verbatim source substring and character offsets |
| `evidence_spans` | All mention spans after rollup, each with section |
| `source_section` | Section header governing the evidence, or `unknown` |
| `contradicting_evidence` | Named conflict when present, else `null` |
| `candidate_code` | Illustrative ICD-10-CM candidate, or `null` when suppressed/unmapped |
| `code_status` | Always `needs_reviewer_confirmation` when a candidate exists |
| `specificity_gaps` | What the reviewer must confirm (type, stage, organism, laterality...), or why the candidate was suppressed |
| `rule_score` | Uncalibrated ordering score. Not a probability |
| `reviewer_action` | `accept_candidate`, `needs_review`, `reject_candidate` |
| `rationale` | One-line reason a reviewer can audit |
| `abstention_reason` | Machine-readable reason when routed to review, else `null` |
| `versions` | Extractor, schema, rules, model, prompt versions for reproducibility |

## Hard validation rules

Enforced in `validate()` and covered by tests; a violation is an error, not a
warning:

1. Evidence text must equal the source substring at the recorded offsets.
2. Negated, family-history, historical, and ruled-out findings are never
   `accept_candidate`.
3. Suspected findings are never certainty `confirmed`.
4. A candidate code is never final: `code_status` must be
   `needs_reviewer_confirmation`.
5. Candidate codes are suppressed unless the experiencer is the patient and
   the status is active or suspected. A mother's diabetes and a negated
   pneumonia carry no code suggestion at all.

## Design notes

Assertion is modelled as separate dimensions (negation, temporality,
experiencer, certainty), following the NegEx/ConText tradition, because those
dimensions fail independently. Uncertain-diagnosis handling is deliberately
not resolved by the extractor: ICD-10-CM treats uncertain diagnoses
differently by setting, so the packet preserves `suspected` status and routes
to a reviewer. Historical conditions get no acute candidate code; history
versus sequelae is a reviewer determination.
