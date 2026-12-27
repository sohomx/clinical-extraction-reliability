import sys, pathlib, json
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parents[1]/"src"))
from extractor import extract, validate
def one(text): return extract({"document_id":"t","text":text})["findings"]
def test_family_not_active():
    f=one("Family History: Mother breast cancer.")
    assert f and f[0]["status"]=="family_history" and f[0]["reviewer_action"]=="reject_candidate"
def test_negation():
    f=one("Assessment: No pneumonia.")
    assert any(x["status"]=="negated" for x in f)
def test_medication_only():
    f=one("Medications: Insulin listed.")
    assert any(x["abstention_reason"]=="medication_only_no_diagnosis" for x in f)
    assert not any(x["condition"]=="diabetes mellitus" and x["status"]=="active" for x in f)
def test_historical():
    f=one("Past History: Stroke in 2019.")
    assert any(x["status"]=="historical" for x in f)
def test_evidence_offsets():
    doc={"document_id":"t","text":"Assessment: Diabetes mellitus active."}; r=extract(doc)
    assert validate(doc,r)==[]
def test_conflict_review():
    f=one("Assessment: Hypertension, white-coat conflict.")
    assert any(x["reviewer_action"]=="needs_review" for x in f)
def test_suspected_not_confirmed():
    f=one("Assessment: Possible urinary tract infection, culture pending.")
    assert any(x["status"]=="suspected" and x["certainty"]!="confirmed" for x in f)
def test_primary_vague_warning():
    f=one("Assessment: Primary weakness, vague reason for SNF stay.")
    assert any(x["abstention_reason"]=="vague_primary_or_symptom" for x in f)
def test_gg_goal_not_performance():
    r=extract({"document_id":"t","text":"Therapy: Goal independent walking. Performance supervision."})
    assert r["gg"] and r["gg"][0]["performance"]=="supervision"
def test_candidate_code_never_final():
    f=one("Assessment: Diabetes mellitus active.")
    assert all(x["code_status"]=="needs_reviewer_confirmation" for x in f if x["candidate_code"])
def test_dataset_size():
    root=pathlib.Path(__file__).resolve().parents[1]
    docs=json.loads((root/"data/documents.json").read_text()); gold=json.loads((root/"data/gold.json").read_text())
    assert len(docs)>=24 and len(gold)==len(docs)
def test_temporal_resolved_later_not_auto_accepted():
    f=one("Hospital Course: Pneumonia treated. Discharge Diagnoses: Pneumonia resolved, history of pneumonia.")
    assert not any(x["condition"]=="pneumonia" and x["status"]=="active" and x["reviewer_action"]=="accept_candidate" for x in f)
    assert any(x.get("abstention_reason")=="temporal_conflict_resolved_later" for x in f)
def test_hp_not_documented_abstains():
    r=extract({"document_id":"t","text":"History: Resident admitted for rehab. Exam: not documented."})
    assert any(q.get("abstention_reason")=="not_documented_provenance" for q in r["review_queue"])
def test_gg_queue_counts_as_review():
    r=extract({"document_id":"t","text":"Therapy: Eating setup only, tray setup by staff."})
    assert r["review_queue"] and r["review_queue"][0]["reviewer_action"]=="needs_review"

def test_candidate_suppressed_for_family_and_negated():
    for text in ("Family History: Mother diabetes.","Assessment: No pneumonia."):
        assert all(x["candidate_code"] is None for x in one(text))
def test_ckd_stage_specificity():
    f=one("Assessment: Chronic kidney disease stage 3 documented by physician.")
    assert f[0]["candidate_code"]=="N18.30" and "stage 3a vs 3b" in f[0]["specificity_gaps"]
def test_hip_replacement_aftercare_candidate():
    f=one("Assessment: Primary reason for SNF aftercare following hip replacement.")
    assert f[0]["candidate_code"]=="Z47.1"
def test_duplicate_mentions_roll_up():
    f=one("Assessment: Fever absent, denies fever.")
    fever=[x for x in f if x["condition"]=="fever"]
    assert len(fever)==1 and fever[0]["mention_count"]==2 and len(fever[0]["evidence_spans"])==2
def test_historical_and_active_same_condition_both_kept():
    f=one("Past History: Diabetes mellitus historical. Assessment: Diabetes mellitus active monitored.")
    assert {x["status"] for x in f if x["condition"]=="diabetes mellitus"}=={"historical","active"}
def test_improved_on_treatment_is_not_historical():
    f=one("Assessment: Anxiety improved on sertraline.")
    assert any(x["condition"]=="anxiety" and x["status"]=="active" for x in f)
def test_documentation_gap_needs_review():
    f=one("Assessment: Dysphagia in therapy note, physician documentation gap.")
    assert any(x["abstention_reason"]=="physician_documentation_gap" for x in f)
def test_tolerated_allergy_conflict_unknown():
    f=one("Allergies: NKDA, conflict childhood penicillin tolerated.")
    assert any(x["status"]=="unknown" and x["reviewer_action"]=="needs_review" for x in f)
