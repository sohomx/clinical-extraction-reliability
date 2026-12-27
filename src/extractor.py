"""Deterministic baseline extractor. Synthetic only. Candidate codes never final."""
import re, hashlib, time, json
VERSIONS={"extractor":"deterministic-v2","schema":"1.1","rules":"2.1","model":"none-deterministic","prompt":"none"}
CONDITIONS=[
 ("diabetes mellitus",r"diabetes(?: mellitus)?|diabetic"),
 ("hypertension",r"hypertension|hypertnesion|high blood pressure"),
 ("pneumonia",r"pneumonia"),
 ("chest pain",r"chest pain"),
 ("stroke",r"stroke|cerebrovascular accident"),
 ("breast cancer",r"breast cancer"),
 ("chronic kidney disease",r"chronic kidney disease|ckd"),
 ("urinary tract infection",r"urinary tract infection|\buti\b"),
 ("copd",r"\bcopd\b|chronic obstructive pulmonary"),
 ("sepsis",r"sepsis"),
 ("smoking",r"smoker|smoking"),
 ("penicillin allergy",r"penicillin"),
 ("multiple sclerosis",r"multiple sclerosis|\bms\b"),
 ("acute kidney injury",r"acute kidney injury|\baki\b"),
 ("heart failure",r"heart failure"),
 ("depression",r"depression|depressed"),
 ("anxiety",r"anxiety|anxious"),
 ("fever",r"fever"),
 ("cough",r"cough"),
 ("shortness of breath",r"shortness of breath|\bsob\b|dyspnea"),
 ("hip replacement aftercare",r"hip replacement|aftercare following.*hip"),
 ("wound infection",r"wound infection"),
 ("dysphagia",r"dysphagia|swallowing difficulty"),
 ("weakness",r"weakness|deconditioning"),
 ("insulin use",r"insulin"),
]
MEDS={"insulin":"diabetes mellitus","metformin":"diabetes mellitus","metformln":"diabetes mellitus","sertraline":"anxiety","antibiotic":"sepsis"}
# Illustrative candidate mapping only. A candidate is emitted solely for a
# patient-experiencer active/suspected finding, always with specificity gaps
# for the reviewer; it is never a final code assignment. Historical stroke
# deliberately maps to nothing here: history vs sequelae is a reviewer call.
CANDIDATE_CODES={"diabetes mellitus":("E11.9",["diabetes type","complications","insulin use"]),
"hypertension":("I10",[]),"pneumonia":("J18.9",["organism","aspiration vs other type"]),
"chronic kidney disease":("N18.9",["stage","cause"]),
"urinary tract infection":("N39.0",["site","catheter association"]),
"copd":("J44.9",["exacerbation","lower respiratory infection"]),
"sepsis":("A41.9",["organism","source","organ dysfunction"]),
"acute kidney injury":("N17.9",["cause"]),
"heart failure":("I50.9",["type","acuity"]),
"dysphagia":("R13.10",["phase"]),
"hip replacement aftercare":("Z47.1",["laterality","presence of artificial joint"])}
def candidate_for(cond,status,experiencer,sentence_low):
    if experiencer!="patient" or status not in ("active","suspected"):
        return None,None,[f"candidate suppressed: status={status}, experiencer={experiencer}"]
    if cond not in CANDIDATE_CODES: return None,None,["no candidate mapping in this packet"]
    code,gaps=CANDIDATE_CODES[cond]; gaps=list(gaps)
    if cond=="chronic kidney disease":
        m=re.search(r"stage\s*([1-5])([ab])?",sentence_low)
        if m:
            stage,sub=m.group(1),m.group(2)
            code={"1":"N18.1","2":"N18.2","4":"N18.4","5":"N18.5"}.get(stage)
            if stage=="3": code={"a":"N18.31","b":"N18.32"}.get(sub,"N18.30")
            gaps=[g for g in gaps if g!="stage"]+(["stage 3a vs 3b"] if stage=="3" and not sub else [])
    return code,"needs_reviewer_confirmation",gaps
VAGUE={"weakness","chest pain","fever","cough","shortness of breath"}
def section_at(text,pos):
    heads=list(re.finditer(r"(?im)(?:^|[.\n]\s*)(assessment|past history|family history|history|exam|plan|medications|allergies|therapy|hospital course|discharge diagnoses?)\s*:",text))
    sec="unknown"
    for h in heads:
        if h.start()<=pos: sec=h.group(1).lower()
    return sec
def context(text,start,end):
    return text[max(0,start-90):min(len(text),end+90)].lower()
def classify(cond,ctx,sec):
    status="active"; certainty="confirmed"; experiencer="patient"; action="accept_candidate"; abstain=None; conf=0.86
    if sec=="family history" or re.search(r"\b(mother|father|sister|brother|family)\b[^.]{0,40}$",ctx[:90]) or "mother" in ctx or "father" in ctx:
        # only if family word near condition in same sentence handled by caller sentence
        pass
    return status,certainty,experiencer,action,abstain,conf

def sentences(text):
    return [(m.group(0),m.start(),m.end()) for m in re.finditer(r"[^.\n]+(?:\.|\n|$)",text) if m.group(0).strip()]

def extract(doc):
    t0=time.perf_counter(); text=doc["text"]; findings=[]; seen=set()
    for sent,s0,s1 in sentences(text):
        low=sent.lower(); sec=section_at(text,s0)
        for cond,pat in CONDITIONS:
            for m in re.finditer(pat,low):
                start=s0+m.start(); end=s0+m.end(); evidence=text[start:end]
                key=(cond,start)
                if key in seen: continue
                seen.add(key)
                status="active"; certainty="confirmed"; experiencer="patient"; action="accept_candidate"; abstain=None; conf=0.86; rationale="Documented condition mention with verbatim evidence."
                # family
                if sec=="family history" or re.search(r"\b(mother|father|sister|brother|family)\b",low):
                    status="family_history"; experiencer="family"; action="reject_candidate"; conf=0.95; rationale="Family experiencer; never active resident diagnosis."
                elif re.search(r"\b(denies|denied|no|without|negative for|not)\b[^.]{0,35}$",low[:m.start()]) or "screen negative" in low or "absent" in low or "ruled out" in low:
                    if "ruled out" in low: status="ruled_out"
                    else: status="negated"
                    certainty="negated"; action="reject_candidate"; conf=0.93; rationale="Negation/ruled-out scope in sentence."
                elif re.search(r"\b(possible|probable|likely|suspected|concern for|rule out|pending)\b",low):
                    status="suspected"; certainty="possible"; action="needs_review"; abstain="suspected_not_confirmed"; conf=0.62; rationale="Uncertain language; reviewer decides setting-specific coding."
                elif re.search(r"\b(history of|prior|former|quit|in 20\d\d|resolved|historical)\b",low) or sec=="past history":
                    if True:
                        status="historical"; certainty="confirmed"; action="reject_candidate"; conf=0.88; rationale="Historical/resolved context; not active without current treatment evidence."
                if cond=="multiple sclerosis" and re.search(r"\bms\b",low) and "multiple sclerosis" not in low:
                    status="unknown"; certainty="unknown"; action="needs_review"; abstain="abbreviation_ambiguity"; conf=0.4; rationale="MS abbreviation ambiguous."
                if cond=="insulin use":
                    status="unknown"; certainty="unknown"; action="needs_review"; abstain="medication_only_no_diagnosis"; conf=0.5; rationale="Medication evidence only; diabetes not inferred."
                if cond=="penicillin allergy" and "tolerated" in low:
                    status="unknown"; certainty="unknown"; action="needs_review"; abstain="allergy_conflict_tolerated"; conf=min(conf,0.5); rationale="NKDA/tolerated mention conflicts with allergy label; reaction and timing needed."
                if "documentation gap" in low:
                    action="needs_review"; abstain="physician_documentation_gap"; conf=min(conf,0.55); rationale="Therapy-note finding without physician documentation; reviewer/query path, not auto-accept."
                if "white-coat" in low or "white coat" in low or "conflict" in low or "contradict" in low:
                    action="needs_review"; abstain="conflicting_evidence"; conf=min(conf,0.58); rationale="Conflicting evidence requires reviewer."
                if cond in VAGUE and status=="active":
                    action="needs_review"; abstain="vague_primary_or_symptom"; conf=min(conf,0.6); rationale="Symptom/vague finding; RTP/primary warning if promoted."
                primary = bool(re.search(r"\b(primary|reason for snf|admitted for rehab|aftercare)\b",low)) and status=="active"
                cand_code,cand_status,spec_gaps=candidate_for(cond,status,experiencer,low)
                findings.append({
                    "document_id":doc["document_id"],"finding_id":f"{doc['document_id']}-{len(findings)+1}",
                    "condition":cond,"status":status,"certainty":certainty,"experiencer":experiencer,
                    "primary_candidate":primary,"evidence_text":evidence,"evidence_start":start,"evidence_end":end,
                    "source_section":sec,"contradicting_evidence":"white-coat/conflict mention" if abstain=="conflicting_evidence" else None,
                    "candidate_code":cand_code,"code_status":cand_status,"specificity_gaps":spec_gaps,
                    "rule_score":conf,"rule_score_note":"uncalibrated rule score, not a probability","reviewer_action":action,"rationale":rationale,"abstention_reason":abstain,
                    "versions":VERSIONS})
    # Temporal reconciliation: a later resolved/historical/negated mention of same
    # condition means an earlier treated/active mention must not auto-accept.
    later_inactive={}
    for f in findings:
        if f["status"] in ("historical","resolved","ruled_out","negated"):
            later_inactive.setdefault(f["condition"],[]).append(f["evidence_start"])
    for f in findings:
        if f["status"]=="active" and f["reviewer_action"]=="accept_candidate" and any(pos>f["evidence_start"] for pos in later_inactive.get(f["condition"],[])):
            f["reviewer_action"]="needs_review"; f["abstention_reason"]="temporal_conflict_resolved_later"; f["rule_score"]=min(f["rule_score"],0.55)
            f["rationale"]="Earlier active/treated mention contradicted by later resolved/historical mention; reviewer decides temporality."
            f["contradicting_evidence"]="later resolved/historical mention in same document"
    # Mention rollup: identical condition/status/action/experiencer mentions
    # collapse to one reviewer item; every span is retained as provenance.
    rolled={}
    for f in findings:
        key=(f["condition"],f["status"],f["reviewer_action"],f["experiencer"])
        if key in rolled:
            r=rolled[key]; r["mention_count"]+=1
            r["evidence_spans"].append({"evidence_text":f["evidence_text"],"evidence_start":f["evidence_start"],"evidence_end":f["evidence_end"],"source_section":f["source_section"]})
        else:
            f["mention_count"]=1
            f["evidence_spans"]=[{"evidence_text":f["evidence_text"],"evidence_start":f["evidence_start"],"evidence_end":f["evidence_end"],"source_section":f["source_section"]}]
            rolled[key]=f
    findings=list(rolled.values())
    # H&P provenance queue: not-documented is an abstention, never invented content.
    hp=[]
    for m in re.finditer(r"not documented", text.lower()):
        hp.append({"item":"H&P provenance","performance":"not documented","reviewer_action":"needs_review","abstention_reason":"not_documented_provenance","evidence_text":text[m.start():m.end()],"evidence_start":m.start(),"evidence_end":m.end(),"rationale":"Section not documented; draft must say so, not invent."})
    # GG slice
    gg=[]
    low=text.lower()
    if "goal" in low and ("independent" in low or "supervision" in low):
        gg.append({"item":"GG mobility","goal":"independent" if "goal" in low else None,"performance":"supervision" if "supervision" in low else "unknown","reviewer_action":"needs_review","rationale":"Goal is not performance."})
    if "setup" in low:
        gg.append({"item":"GG eating","performance":"setup/cleanup","reviewer_action":"needs_review","rationale":"Setup is not independent."})
    if "refused" in low:
        gg.append({"item":"GG walking","performance":"refused/not attempted","reviewer_action":"needs_review","rationale":"Refusal is not dependent."})
    latency=(time.perf_counter()-t0)*1000
    tokens=max(1,len(text.split()))
    return {"document_id":doc["document_id"],"findings":findings,"gg":gg,"hp":hp,"review_queue":gg+hp,"latency_ms":round(latency,3),"tokens":tokens,"estimated_cost_usd":0.0,"versions":VERSIONS,"checksum":hashlib.sha256(text.encode()).hexdigest()[:16]}

def validate(doc,result):
    errors=[]
    for f in result["findings"]:
        if doc["text"][f["evidence_start"]:f["evidence_end"]]!=f["evidence_text"]: errors.append(f"evidence offset mismatch {f['finding_id']}")
        if f["status"] in ("negated","family_history","historical","ruled_out") and f["reviewer_action"]=="accept_candidate": errors.append(f"inactive accepted {f['finding_id']}")
        if f["status"]=="suspected" and f["certainty"]=="confirmed": errors.append(f"suspected confirmed {f['finding_id']}")
        if f["candidate_code"] and f["code_status"]!="needs_reviewer_confirmation": errors.append(f"candidate final {f['finding_id']}")
        if f["candidate_code"] and (f["experiencer"]!="patient" or f["status"] not in ("active","suspected")): errors.append(f"candidate not suppressed {f['finding_id']}")
    return errors
