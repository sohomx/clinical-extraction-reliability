# Production architecture and PHI controls mapping

This is a design mapping to validate with compliance, security, and the
clinical reviewers who own the workflow. It is not a claim of production
ownership, HIPAA compliance, or vendor coverage. Nothing in this repository
processes real patient data.

## Shape

```text
intake (scanned PDF / EHR export)
  -> object storage: raw document + checksum, access-logged
  -> queue message: document id only, never document text or PHI
  -> container worker: OCR -> sectioning -> minimum-necessary context
  -> model call (structured output, pinned model + prompt version)
  -> schema validation + verbatim evidence-offset verification
  -> deterministic rules (negation / temporality / experiencer / certainty,
     temporal reconciliation, candidate suppression)
  -> reviewer queue (facility-scoped access, full provenance per item)
  -> evaluation store: documents, extractions, reviewer rulings, metric runs
  -> release gate: frozen evaluation set must pass before rollout widens
```

## Controls to validate before any production data

- **BAA scope, per vendor and per feature.** Every service that creates,
  receives, maintains, or transmits PHI needs coverage for the exact features
  used, including OCR, model endpoints, embeddings, logging, and analytics.
  Preview features and consumer tools are common gaps; verify by name.
- **Minimum necessary.** Send the model the sections the task needs, not the
  whole chart. Queue messages carry ids, not text.
- **PHI-bearing derivatives.** Prompts, completions, traces, embeddings,
  caches, search indexes, tickets, and error reports can all contain PHI and
  need the same handling as the source document. De-identification, where
  used, must follow a recognized method; ad hoc redaction is not
  de-identification.
- **Access and audit.** Facility-scoped reviewer access, least-privilege
  service identities, managed secrets, encryption in transit and at rest, and
  an audit trail of who saw which packet and what they ruled.
- **Retention and deletion.** Defined retention for raw documents, derivatives,
  and logs, with deletion that actually reaches backups and indexes.
- **Reliability mechanics.** Idempotent processing keyed by document checksum,
  retry with backoff, dead-letter handling for poison documents, and no
  silent drops: a failed document is a visible queue item.
- **Change control.** Model, prompt, schema, and rules versions pinned and
  recorded on every finding; evaluation on a frozen clinician-labelled set
  before release; canary rollout with rollback; per-document cost ceiling and
  latency budgets (p50/p95) monitored like accuracy.
- **Human authority.** Candidate codes are never final. Reviewer rulings are
  the source of truth and feed the rule/test loop; the system abstains rather
  than guessing on conflict, ambiguity, or missing documentation.

## What this packet demonstrates of that shape

Evidence-offset validation, assertion dimensions, abstention with named
reasons, candidate suppression, mention rollup, burden accounting, version
stamping on every finding, and a dry-run LLM measurement harness with a hard
call cap. Storage, queueing, OCR, identity, and compliance controls are
described here, not implemented.
