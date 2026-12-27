# Limitations

What this packet does not prove, stated before anyone has to ask.

- **Synthetic, author-labelled data.** 32 invented documents with
  single-expectation gold labels prove method, not accuracy on real charts,
  coding quality, or payment impact. Gold is not clinician-adjudicated.
- **Metric scope.** Precision/recall are condition-level set matches; extra
  true mentions count as false positives, so precision is a lower bound by
  design, and recall of 1.0 covers 28 expected conditions in a set built
  around the baseline's own traps. Mention-level and code-level accuracy are
  not measured. Evidence validity checks offset integrity, not clinical
  support. Abstention recall is document-level and does not measure
  over-abstention. Burden is item counts, not reviewer minutes.
- **No live LLM measurement.** The deterministic baseline is the measured
  system. The LLM adapter is a contract plus dry-run harness; no provider is
  wired, no keys are read, and deterministic repeatability is not evidence
  about model variance. A frozen model/prompt/settings protocol with flip
  rate is required before any stability claim.
- **Candidate codes are illustrative.** Mappings carry named specificity gaps
  and are suppressed for negated/family/historical findings, but they are not
  coding determinations. Uncertain-diagnosis treatment is setting-specific
  under ICD-10-CM and is left to the reviewer. History versus sequelae,
  primary-diagnosis selection, PDPM classification, and MDS item coding are
  reviewer/clinician determinations this packet only queues.
- **No domain credentials claimed.** No professional ICD-10-CM coding,
  production PHI handling under HIPAA, PDPM/MDS expertise, or Azure
  production ownership. The architecture document is a mapping to validate.
- **Rule scores are uncalibrated.** They order the queue; they are not
  probabilities and must not be thresholded as if they were.
- **Lexicon-bound baseline.** The deterministic extractor only sees its
  condition vocabulary and sentence-level context. Real charts need OCR,
  sectioning, abbreviation handling, and multi-document reconciliation that
  this packet names but does not implement.
- **Known failure retained.** syn-017 copy-forward heart failure is a status
  miss against gold, counted rather than tuned away.
