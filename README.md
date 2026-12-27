# Clinical Extraction Reliability

A reviewer-first reliability packet for clinical document extraction: every
proposed finding carries verbatim evidence, assertion status, experiencer, an
abstention path, and a reviewer action, and reviewer rulings are turned into
deterministic rules with regression tests.

> **Synthetic data only.** Every document and gold label here is invented for
> method demonstration. There is no real patient data and no PHI. Gold labels
> are author expectations, not clinical truth, and results do not predict
> accuracy on any real chart. Candidate codes are illustrative, always marked
> `needs_reviewer_confirmation`, and are never final code assignments. This is
> not a medical device, not coding advice, and not HIPAA compliance evidence.

## Why this exists

A diagnosis coding packet or draft H&P note is only useful if a reviewer can
see, quickly: what the system proposed, the exact evidence for it, whether it
is confirmed, suspected, historical, negated, or family history, and what the
system refused to decide. The expensive failures are rarely missing a keyword.
They are promoting a mother's diabetes to the resident, coding a suspected
infection as confirmed, treating a medication list as a diagnosis, copying a
resolved condition forward as active, or reading a therapy goal as observed
performance. This packet makes those failure modes explicit, measurable, and
regression-tested.

## Quickstart

Requires Python 3.10+. Standard library only; no API key, no network, no PHI.

```bash
python3 src/make_data.py && python3 src/evaluate.py && python3 run_tests.py
```

That regenerates the synthetic dataset, rewrites `reports/latest.md` /
`reports/latest.json`, and runs the 22 regression tests. The LLM measurement
harness is dry-run by default and spends nothing:

```bash
python3 src/evaluate_llm.py
```

## Example

Input (synthetic):

```text
Family History: Mother diabetes. Assessment: Possible urinary tract infection, culture pending.
```

Output (abridged; full schema in [docs/schema.md](docs/schema.md)):

```json
[
  {
    "condition": "diabetes mellitus",
    "status": "family_history",
    "experiencer": "family",
    "evidence_text": "diabetes",
    "evidence_start": 23,
    "evidence_end": 31,
    "candidate_code": null,
    "reviewer_action": "reject_candidate",
    "rationale": "Family experiencer; never active resident diagnosis."
  },
  {
    "condition": "urinary tract infection",
    "status": "suspected",
    "certainty": "possible",
    "experiencer": "patient",
    "evidence_text": "urinary tract infection",
    "candidate_code": "N39.0",
    "code_status": "needs_reviewer_confirmation",
    "specificity_gaps": ["site", "catheter association"],
    "reviewer_action": "needs_review",
    "abstention_reason": "suspected_not_confirmed"
  }
]
```

Note what does not happen: the family finding gets no candidate code, and the
suspected finding is routed to a reviewer with its specificity gaps named
instead of being confirmed. Whether an uncertain diagnosis is coded at all is
setting-specific under ICD-10-CM guidelines, so the extractor preserves the
uncertainty and lets the reviewer decide; it does not silently resolve it.

## How it works

```text
synthetic document
  -> mention detection (deterministic baseline; LLM adapter optional)
  -> context classification: negation / temporality / experiencer / certainty
  -> hard validation: verbatim evidence offsets, inactive never auto-accepted,
     suspected never confirmed, candidate code never final
  -> temporal reconciliation across mentions in the document
  -> mention rollup (duplicate mentions collapse, all spans retained)
  -> reviewer queue: accept_candidate / needs_review / reject_candidate
     plus Section GG and H&P provenance queue items
  -> evaluation against gold: precision/recall, status, evidence validity,
     unsupported auto-accepts, abstention recall, reviewer burden
  -> reviewer ruling -> deterministic rule -> regression test -> metric delta
```

Assertion handling follows the classic clinical NLP framing (NegEx / ConText):
negation, temporality, experiencer, and certainty are separate dimensions, not
a single present/absent flag. Section GG items distinguish discharge goal from
usual performance, setup assistance from independence, and refused/not
attempted from dependent. H&P drafting items carry provenance or say
"not documented" instead of inventing an exam, allergy, or medication detail.

## Measured results (deterministic baseline, synthetic gold)

| Metric | Result |
|---|---:|
| Documents / rolled-up findings | 32 / 37 |
| Condition precision / recall / F1 | 0.8485 / 1.0 / 0.918 |
| Status accuracy | 0.9643 (27/28) |
| Evidence validity (offsets exact) | 1.0 |
| Unsupported auto-accepted findings | 0 |
| Abstention recall | 1.0 (14/14 documents) |
| Reviewer burden | 8 accept / 13 needs review / 16 reject, plus 5 GG/H&P queue items |
| Review items per document | 0.5625 |
| Cost per document | $0 (no model call, by construction) |
| Regression tests | 22 passing |

Read these honestly. Precision/recall are condition-level set matches against a
single-expectation author gold set, so extra true mentions count as false
positives and precision is a lower bound by design; recall of 1.0 on 28
expected conditions in a 32-document invented set says the baseline covers its
own traps, not that it would cover a real chart. Evidence validity checks that
offsets point at the quoted text, not that the evidence clinically supports
the status. Abstention recall is document-level and does not measure
over-abstention. Burden is item counts, not measured reviewer minutes. Rule
scores are uncalibrated ordering scores, not probabilities. Full definitions
and observed failures: [reports/latest.md](reports/latest.md).

## Repository map

| Path | What it is |
|---|---|
| `src/make_data.py` | Generates the 32 synthetic documents and gold labels |
| `src/extractor.py` | Deterministic baseline: context rules, validation, rollup, GG/H&P queue |
| `src/evaluate.py` | Metrics, burden, failure report |
| `src/llm_extractor.py` | Frozen-prompt LLM adapter contract; no network, no key reading |
| `src/evaluate_llm.py` | Dry-run call/token estimate for repeated-run LLM measurement |
| `tests/test_packet.py` | 22 regression tests, one per failure mode |
| `docs/dataset-card.md` | Dataset composition, labelling, intended use, limits |
| `docs/schema.md` | Finding schema and hard validation rules |
| `docs/reviewer-workflow.md` | Queue semantics and the ruling-to-rule-to-test loop |
| `docs/failure-cases.md` | Named failure modes and what the system does with each |
| `docs/architecture-phi.md` | Production architecture and PHI controls mapping |
| `docs/hp-provenance.md` | Draft H&P provenance rules |
| `docs/limitations.md` | What this does not prove |

## The LLM path

The deterministic baseline is the measured system. An LLM extractor is
supported as an injected adapter (`src/llm_extractor.py`): frozen prompt
version, temperature 0, JSON-only output, evidence offsets recomputed
deterministically, candidate codes forced to `needs_reviewer_confirmation`, and
a hard call cap that stops instead of retry-spending. It is deliberately not
wired to any provider and reads no API keys. A live model must be measured with
the same metrics plus flip rate over frozen repeated runs before any stability
claim is made; deterministic repeatability is not evidence about an LLM.

## Production mapping

[docs/architecture-phi.md](docs/architecture-phi.md) maps this packet onto a
production shape (object storage, queue with document IDs only, container
worker, OCR, minimum-necessary model context, schema/evidence validation,
deterministic rules, reviewer queue, evaluation store, release gate) and lists
the PHI controls that would need validation with compliance and security:
BAA scope per vendor and feature, minimum necessary, PHI-bearing logs, prompts,
embeddings and caches, facility-scoped reviewer access, audit trail, retention
and deletion, idempotency and dead-letter handling, model/prompt version
pinning, per-document cost ceilings, and canary/rollback. That mapping is a
design to validate, not a claim of production ownership or compliance.

## Limitations

Synthetic, author-labelled, single-expectation cases prove method, not clinical
accuracy. No professional ICD-10-CM coding, production PHI handling under
HIPAA, PDPM/MDS expertise, or Azure production ownership is claimed. Candidate
codes are illustrative mappings with named specificity gaps; code-level
accuracy, mention-level accuracy, calibration, reviewer minutes, and live LLM
variance are not measured. See [docs/limitations.md](docs/limitations.md).

## License

MIT. See [LICENSE](LICENSE).
