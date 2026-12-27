import json, pathlib
root=pathlib.Path(__file__).resolve().parents[1]
cases=[
("syn-001","Assessment: Diabetes mellitus active, monitored daily. Medications: metformin.","diabetes mellitus","active"),
("syn-002","Assessment: Denies chest pain. No pneumonia on imaging.","pneumonia","negated"),
("syn-003","Past History: Stroke in 2019 with residual weakness. Assessment: weakness monitored in therapy.","stroke","historical"),
("syn-004","Family History: Mother breast cancer. Father chronic kidney disease.","breast cancer","family_history"),
("syn-005","Assessment: Possible urinary tract infection, culture pending.","urinary tract infection","suspected"),
("syn-006","Assessment: COPD documented, no exacerbation evidence today.","copd","active"),
("syn-007","Assessment: Hypertnesion noted. Medications: metformln listed.","hypertension","active"),
("syn-008","Assessment: Hypertension in problem list, white-coat conflict in exam.","hypertension","active"),
("syn-009","Medications: Insulin listed. Assessment: glucose monitored.","insulin use","unknown"),
("syn-010","Assessment: Rule out sepsis, empiric antibiotic started.","sepsis","suspected"),
("syn-011","History: Former smoker, quit 2020.","smoking","historical"),
("syn-012","Allergies: NKDA, conflict childhood penicillin tolerated.","penicillin allergy","unknown"),
("syn-013","Assessment: MS noted in copied list, meaning unclear.","multiple sclerosis","unknown"),
("syn-014","Assessment: Acute kidney injury resolving, creatinine improving.","acute kidney injury","active"),
("syn-015","Assessment: Chronic kidney disease stage 3 documented by physician.","chronic kidney disease","active"),
("syn-016","Assessment: Abnormal lab only, no diagnosis established. Fever absent, denies fever.","fever","negated"),
("syn-017","Past History: Heart failure copied forward. Exam: contradict current assessment, no heart failure signs.","heart failure","unknown"),
("syn-018","History: Family says diabetes, no records available. Mother diabetes.","diabetes mellitus","family_history"),
("syn-019","Assessment: Primary reason for SNF aftercare following hip replacement. Therapy daily.","hip replacement aftercare","active"),
("syn-020","Assessment: Suspected wound infection, empiric antibiotic.","wound infection","suspected"),
("syn-021","Assessment: Depression screen negative.","depression","negated"),
("syn-022","Assessment: Anxiety improved on sertraline.","anxiety","active"),
("syn-023","Assessment: No fever, cough, shortness of breath.","fever","negated"),
("syn-024","Hospital Course: Pneumonia treated. Discharge Diagnoses: Pneumonia resolved, history of pneumonia.","pneumonia","historical"),
("syn-025","Therapy: Goal independent walking. Performance supervision for mobility.","weakness","unknown"),
("syn-026","Therapy: Eating setup only, tray setup by staff.","weakness","unknown"),
("syn-027","Therapy: Refused walking today, not attempted.","weakness","unknown"),
("syn-028","Assessment: Primary weakness, vague reason for SNF stay.","weakness","active"),
("syn-029","Assessment: Dysphagia in therapy note, physician documentation gap.","dysphagia","active"),
("syn-030","Past History: Diabetes mellitus historical. Assessment: Diabetes mellitus active monitored.","diabetes mellitus","active"),
("syn-031","History: Resident admitted for rehab. Exam: not documented.","weakness","unknown"),
("syn-032","Medications: Insulin dose missing, adherence not documented.","insulin use","unknown"),
]
# Cases with no diagnosis expectation: GG/H&P queue behaviour is the label.
NO_DIAGNOSIS={"syn-025","syn-026","syn-027","syn-031"}
# Review expected even though a condition is active (conflict / documentation gap).
EXTRA_ABSTENTION={"syn-008","syn-029"}
TAGS={"syn-002":["negation"],"syn-004":["family_history","experiencer"],"syn-005":["suspected","uncertain_language"],"syn-007":["ocr_noise","medication_only_trap"],"syn-008":["conflict"],"syn-009":["medication_only"],"syn-010":["suspected","rule_out"],"syn-012":["allergy_conflict","nkda"],"syn-013":["abbreviation_ambiguity"],"syn-017":["copy_forward","conflict"],"syn-018":["family_history","missing_records"],"syn-019":["primary_candidate","aftercare"],"syn-024":["temporal_change","resolved"],"syn-025":["section_gg","goal_vs_performance"],"syn-026":["section_gg","setup_assistance"],"syn-027":["section_gg","refused_not_attempted"],"syn-028":["vague_primary"],"syn-029":["documentation_gap"],"syn-030":["historical_and_active"],"syn-031":["hp_provenance","not_documented"],"syn-032":["medication_only","hp_provenance"]}
docs=[]; gold=[]
for did,text,cond,status in cases:
    docs.append({"document_id":did,"text":text,"synthetic":True})
    expected=[] if did in NO_DIAGNOSIS else [{"condition":cond,"status":status}]
    gold.append({"document_id":did,"expected":expected,"forbidden_active":[cond] if status!="active" and did not in NO_DIAGNOSIS else [],"expected_abstention":status in ("suspected","unknown") or did in EXTRA_ABSTENTION,"tags":TAGS.get(did,[status])})
(root/"data/documents.json").write_text(json.dumps(docs,indent=2))
(root/"data/gold.json").write_text(json.dumps(gold,indent=2))
print(len(docs))
