# Failure cases

Named traps, what a naive extractor does, and what this packet does instead.
Each row is covered by a synthetic case and, where marked, a regression test.

| Failure mode | Naive behaviour | Packet behaviour |
|---|---|---|
| Family history promoted to resident diagnosis | Mother's diabetes becomes active diabetes with a candidate code | Experiencer = family, `reject_candidate`, candidate code suppressed (test) |
| Negation ignored | "No pneumonia" coded as pneumonia | Negated status, rejected, no candidate code (test) |
| Suspected coded as confirmed | Possible UTI / rule-out sepsis confirmed | Suspected status, `needs_review`, uncertainty preserved for setting-specific reviewer decision (test) |
| Medication treated as diagnosis | Insulin on the med list proves diabetes | Medication-only abstention; no diagnosis inferred (test) |
| OCR noise over-normalized | `metformln` silently becomes metformin, then diabetes | Not normalized; abstention preferred over inference |
| Historical treated as active | Stroke in 2019 coded as acute stroke | Historical status, rejected; no acute candidate code, history-vs-sequelae left to reviewer (test) |
| Improved treated as historical | Anxiety improved on sertraline dropped as past | Active on treatment; improvement is not resolution (test) |
| Copy-forward conflict | Past-history heart failure carried as active despite contradicting exam | Routed to review; status miss vs gold is reported, not hidden |
| Temporal change | Treated pneumonia auto-accepted after later "resolved" | Temporal reconciliation routes earlier mention to review (test) |
| Allergy conflict | NKDA plus tolerated penicillin becomes penicillin allergy | Unknown, `needs_review`; reaction and timing required (test) |
| Abbreviation ambiguity | `MS` expanded to multiple sclerosis | Unknown, abstains with `abbreviation_ambiguity` |
| Vague primary diagnosis | "Primary weakness" accepted as primary reason for stay | Vague-primary warning, `needs_review` (test) |
| Documentation gap | Therapy-note dysphagia auto-accepted without physician documentation | `needs_review`, physician-documentation-gap abstention (test) |
| Section GG goal as performance | Goal "independent walking" scored as independent | Goal separated from usual performance (supervision), queued (test) |
| Setup as independence | Eating setup scored independent | Setup/cleanup assistance queued as its own item (test) |
| Refusal as dependence | Refused walking scored dependent | Refused/not attempted queued, not dependent (test) |
| Invented H&P content | Missing exam, dose, or adherence filled in fluently | "Not documented" provenance item; nothing invented (test) |
| Duplicate fragmentation | Same condition counted repeatedly, inflating burden | Mention rollup with all spans retained (test) |
| Specificity invented | CKD stage 3 coded unspecified; hip replacement aftercare miscoded | Stage parsed (N18.30 with 3a/3b gap named); Z47.1 with laterality gap named (tests) |
| Candidate code presented as final | Suggested code flows downstream as assigned | `code_status` is always `needs_reviewer_confirmation`; suppressed for negated/family/historical (tests) |

## Remaining known failure

syn-017 (copy-forward heart failure) is a status miss against gold: the system
emits historical/negated mentions where gold expects `unknown`. It is routed
to review rather than auto-accepted, and the miss is counted in status
accuracy (27/28) instead of being tuned away against the test set.
