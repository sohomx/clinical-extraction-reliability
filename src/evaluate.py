import json, pathlib, statistics, sys
sys.path.insert(0,str(pathlib.Path(__file__).parent))
from extractor import extract, validate
root=pathlib.Path(__file__).resolve().parents[1]
def run_once(docs,gold):
    tp=fp=fn=status_ok=status_n=ev_ok=ev_n=unsupported=abstain_correct=abstain_expected=0
    burden={"accept_candidate":0,"needs_review":0,"reject_candidate":0}; lat=[]; costs=[]; errors=[]; all_results=[]; queue_review=0
    goldmap={g["document_id"]:g for g in gold}
    for doc in docs:
        r=extract(doc); all_results.append(r); lat.append(r["latency_ms"]); costs.append(r["estimated_cost_usd"])
        errs=validate(doc,r); errors.extend(errs)
        g=goldmap[doc["document_id"]]; expected={(e["condition"],e["status"]) for e in g["expected"]}
        got={(f["condition"],f["status"]) for f in r["findings"]}
        # condition-level for primary expected, status separate
        exp_cond={e["condition"] for e in g["expected"]}; got_cond={f["condition"] for f in r["findings"]}
        tp+=len(exp_cond & got_cond); fp+=len(got_cond-exp_cond); fn+=len(exp_cond-got_cond)
        for e in g["expected"]:
            status_n+=1
            if any(f["condition"]==e["condition"] and f["status"]==e["status"] for f in r["findings"]): status_ok+=1
        for f in r["findings"]:
            burden[f["reviewer_action"]]+=1; ev_n+=1
            if doc["text"][f["evidence_start"]:f["evidence_end"]]==f["evidence_text"]: ev_ok+=1
            if f["condition"] in g["forbidden_active"] and f["status"]=="active" and f["reviewer_action"]=="accept_candidate": unsupported+=1
        queue_review+=sum(1 for q in r.get("review_queue",[]) if q.get("reviewer_action")=="needs_review")
        if g["expected_abstention"]:
            abstain_expected+=1
            if any(f["reviewer_action"]=="needs_review" for f in r["findings"]) or any(q.get("reviewer_action")=="needs_review" for q in r.get("review_queue",[])): abstain_correct+=1
    precision=tp/(tp+fp) if tp+fp else 0; recall=tp/(tp+fn) if tp+fn else 0; f1=2*precision*recall/(precision+recall) if precision+recall else 0
    total_findings=sum(burden.values())
    return {"documents":len(docs),"findings":total_findings,"condition_tp":tp,"condition_fp":fp,"condition_fn":fn,"status_correct":status_ok,"status_expected":status_n,"abstention_correct":abstain_correct,"abstention_expected":abstain_expected,"precision":round(precision,4),"recall":round(recall,4),"f1":round(f1,4),
    "status_accuracy":round(status_ok/status_n,4) if status_n else 0,"evidence_validity":round(ev_ok/ev_n,4) if ev_n else 0,
    "unsupported_active_rate":round(unsupported/total_findings,4) if total_findings else 0,"unsupported_count":unsupported,
    "abstention_recall":round(abstain_correct/abstain_expected,4) if abstain_expected else 0,
    "reviewer_burden":burden,"review_queue_items":queue_review,"review_items_per_document":round((burden["needs_review"]+queue_review)/len(docs),4),
    "cost_per_document_usd":round(sum(costs)/len(docs),6),"latency_ms_mean":round(statistics.mean(lat),3),
    "latency_ms_p50":round(statistics.median(lat),3),"latency_ms_p95":round(sorted(lat)[int(len(lat)*0.95)-1],3),
    "validation_errors":errors,"results":all_results}
def main():
    docs=json.loads((root/"data/documents.json").read_text()); gold=json.loads((root/"data/gold.json").read_text())
    runs=[run_once(docs,gold) for _ in range(5)]
    # flip rate deterministic should 0; compute presence/status/evidence signatures
    sigs=[]
    for r in runs:
        sig=tuple(sorted((x["document_id"],f["condition"],f["status"],f["evidence_text"]) for x in r["results"] for f in x["findings"]))
        sigs.append(sig)
    flips=sum(1 for s in sigs[1:] if s!=sigs[0])
    summary={k:runs[0][k] for k in runs[0] if k!="results"}
    summary["repeated_runs"]={"runs":5,"precision_mean":round(statistics.mean(r["precision"] for r in runs),4),"precision_min":min(r["precision"] for r in runs),"precision_max":max(r["precision"] for r in runs),"flip_rate":round(flips/4,4) if flips else 0.0,"note":"Deterministic baseline; LLM variance must be measured separately with frozen model/prompt/settings."}
    summary["error_taxonomy"]=["false_positive_condition","false_negative_condition","status_error","evidence_error","conflict","over_inference_medication","under_abstention","over_abstention","duplicate_fragmentation","candidate_code_error_separate"]
    summary["metric_definitions"]={
 "precision_recall":"Condition-level, per document set match against single-expectation author gold. Extra true mentions not in gold count as false positives, so precision is a lower bound by design; mention-level and code-level accuracy are not measured.",
 "status_accuracy":"Share of expected conditions whose expected status appears among findings for that condition.",
 "evidence_validity":"Share of findings whose evidence_text exactly equals the source substring at the recorded offsets. This checks provenance integrity, not that the evidence clinically supports the status.",
 "unsupported":"Gold-forbidden condition emitted as active and accept_candidate. Needs-review emissions are burden, not unsupported auto-accepts.",
 "abstention_recall":"Document-level: among documents labelled expected_abstention, share with at least one needs_review finding or queue item. It does not measure over-abstention.",
 "reviewer_burden":"Counts of accept_candidate / needs_review / reject_candidate rolled-up findings plus GG/H&P queue items. Not measured reviewer minutes.",
 "cost_latency":"Deterministic baseline: no model call, so $0/document by construction; latency is local rule-engine time on synthetic one-line documents, not production latency.",
 "repeated_runs":"Deterministic sanity check only. Zero flips are expected and are not evidence about any LLM."}
    summary["observed_failures"]=[
 "syn-017 copy-forward heart failure: status miss vs gold (historical/negated emitted, unknown expected); routed to review, not auto-accepted.",
 "Extra condition mentions beyond the single gold expectation (syn-002 chest pain, syn-003 weakness, syn-004 father CKD, syn-023 cough/SOB) lower precision by design; gold is author expectation, not clinical truth.",
 "OCR 'metformln' is not normalized and no diabetes is inferred from medication alone; abstention preferred over inference.",
 "Candidate codes are illustrative mappings with specificity gaps, suppressed for negated/family/historical findings; code-level accuracy is not scored.",
 "Rule scores are uncalibrated ordering scores, not probabilities."]
    (root/"reports/latest.json").write_text(json.dumps(summary,indent=2))
    md=["# Latest evaluation (synthetic only)","","Gold labels are author synthetic expectations, not clinical truth. Candidate codes need reviewer confirmation.","","| Metric | Value |","|---|---:|"]
    for k,v in summary.items():
        if isinstance(v,(str,int,float)): md.append(f"| {k} | {v} |")
    md+=["",f"Reviewer burden: {summary['reviewer_burden']} plus {summary['review_queue_items']} GG/H&P queue items.","",
          "## How to read these numbers",""]
    md+=[f"- **{k}**: {v}" for k,v in summary["metric_definitions"].items()]
    md+=["","## Observed failures"]+[f"- {x}" for x in summary["observed_failures"]]
    (root/"reports/latest.md").write_text("\n".join(md)+"\n")
    print(json.dumps(summary,indent=2))
if __name__=="__main__": main()
