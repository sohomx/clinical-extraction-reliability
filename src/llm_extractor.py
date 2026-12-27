"""LLM extractor interface + frozen measurement harness. NO network call by default.

Senior contract: model proposes JSON findings; deterministic validate() + rules decide
what survives. A provider adapter must be explicitly injected by the caller with a
capped budget; this module never reads API keys and never spends.
"""
import json, hashlib, time
PROMPT_VERSION="clinical-extract-v1"
SYSTEM=("Extract candidate clinical findings as JSON only. Synthetic documents only. "
"Every finding needs verbatim evidence_text copied from the document, status "
"(active/historical/resolved/suspected/ruled_out/family_history/negated/unknown), "
"certainty, experiencer, rule_score (uncalibrated, not a probability), reviewer_action "
"(accept_candidate/needs_review/reject_candidate), abstention_reason or null. "
"Negated/family/historical are never active. Suspected is never confirmed. "
"Medication alone never proves a diagnosis. Candidate codes are never final: "
"code_status must be needs_reviewer_confirmation. If evidence is missing, abstain.")
def build_prompt(doc):
    return {"prompt_version":PROMPT_VERSION,"system":SYSTEM,
            "user":f"Document {doc['document_id']}:\n{doc['text']}\nReturn {{\"findings\":[...]}} only.",
            "temperature":0,"response_format":"json_object"}
def estimate_tokens(text): return max(1,(len(text)+3)//4)  # rough, labelled estimate
def dry_run(docs,runs=5):
    per=[estimate_tokens(build_prompt(d)["system"]+build_prompt(d)["user"]) for d in docs]
    return {"mode":"dry-run-no-spend","documents":len(docs),"runs":runs,"calls":len(docs)*runs,
      "est_input_tokens_per_call_mean":round(sum(per)/len(per),1),
      "est_input_tokens_total":sum(per)*runs,
      "est_output_tokens_total_assumed_400_per_call":400*len(docs)*runs,
      "note":"Token counts are character estimates, not provider usage. No API call made."}
class LLMExtractor:
    """Inject call_model(prompt_dict)->str. Budget guard is caller's hard cap."""
    def __init__(self,call_model,model_id,max_calls):
        self.call_model=call_model; self.model_id=model_id; self.max_calls=max_calls; self.calls=0
    def extract(self,doc):
        if self.calls>=self.max_calls: raise RuntimeError("LLM call cap reached; stop, do not retry-spend")
        self.calls+=1; t0=time.perf_counter(); raw=self.call_model(build_prompt(doc))
        parsed=json.loads(raw)  # malformed JSON fails loudly -> needs_review upstream, never guessed
        findings=[]
        for i,f in enumerate(parsed.get("findings",[]),1):
            ev=f.get("evidence_text",""); start=doc["text"].find(ev) if ev else -1
            findings.append({**f,"document_id":doc["document_id"],"finding_id":f"{doc['document_id']}-llm-{i}",
              "evidence_start":start,"evidence_end":start+len(ev) if start>=0 else -1,
              "code_status":"needs_reviewer_confirmation" if f.get("candidate_code") else None,
              "versions":{"extractor":"llm-v2","model":self.model_id,"prompt":PROMPT_VERSION,"schema":"1.1","rules":"2.1"}})
        return {"document_id":doc["document_id"],"findings":findings,"gg":[],"hp":[],"review_queue":[],
          "latency_ms":round((time.perf_counter()-t0)*1000,3),"tokens":estimate_tokens(doc["text"]),
          "estimated_cost_usd":None,"checksum":hashlib.sha256(doc["text"].encode()).hexdigest()[:16]}
