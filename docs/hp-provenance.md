# Draft H&P provenance rules

A draft note is only safe if every sentence can be traced to source evidence
or is explicitly marked as not documented. Fluency is not evidence.

## Rules

- Every drafted field carries provenance (evidence text, offsets, section) or
  reads "not documented". Missing content is a queue item, never filled in.
- Never invent: examination findings, review-of-systems negatives, allergy
  reactions, medication dose/route/frequency/adherence, dates, active
  conditions, or plan orders.
- Allergies: NKDA only when explicitly documented; a tolerated-medication
  mention conflicting with NKDA is a review item, and a reaction is required
  before an allergy is asserted.
- Medications: name, dose, route, frequency, and source, or the gap is named.
  A medication alone never proves its indication as an active diagnosis.
- Assessment certainty is preserved: suspected stays suspected in the draft,
  with the same abstention reason the reviewer sees in the coding packet.
- Family history stays in the family-history section with family experiencer;
  it is never promoted into the resident's problem list.
- Copy-forward text is treated as a claim to verify against current sections,
  not as current evidence. Conflicts route to review with both spans shown.

## Metrics that matter

Unsupported sentence rate, invented exam/allergy/medication rate, provenance
coverage (share of drafted fields with verified evidence), abstention rate by
section, and clinician edit time per draft. This packet implements the
provenance queue items (syn-031, syn-032) and counts them in reviewer burden;
it does not generate draft prose or measure edit time.
