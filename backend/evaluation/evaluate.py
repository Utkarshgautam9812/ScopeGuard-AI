"""Small synthetic fixture evaluation; not representative of production data."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from main import local_extract,review
cases=json.loads(Path(__file__).with_name("cases.json").read_text())
field_total=field_ok=tp=fp=fn=passed=0
records=[]
for case in cases:
    r=review(case["request"],local_extract(case["request"]),"rules","evaluation")
    errors=[]
    for field,expected in case["fields"].items():
        statuses={i["status"] for i in r["items"] if i["field"]==field}
        actual="Unclear" if "Unclear" in statuses else "Confirmed" if "Confirmed" in statuses else "Missing"
        field_total+=1;field_ok+=actual==expected
        if actual!=expected:errors.append(f"{field}: expected {expected}, got {actual}")
    actual={x["field"] for x in r["conflicts"]};expected=set(case["conflicts"])
    tp+=len(actual&expected);fp+=len(actual-expected);fn+=len(expected-actual)
    if actual!=expected:errors.append(f"conflicts expected {sorted(expected)} got {sorted(actual)}")
    for word in case.get("forbidden_checklist",[]):
        if any(word in t.lower() for t in r["checklist"]):errors.append(f"Forbidden deliverable: {word}")
    passed+=not errors
    records.append({"id":case["id"],"pass":not errors,"errors":errors})
out={"cases":len(cases),"whole_case_pass":passed,"field_assertions":field_total,"field_correct":field_ok,"field_accuracy":round(field_ok/field_total,4),"conflict_precision":round(tp/(tp+fp),4) if tp+fp else None,"conflict_recall":round(tp/(tp+fn),4) if tp+fn else None,"conflict_tp":tp,"conflict_fp":fp,"conflict_fn":fn,"mode":"rules; synthetic fixtures, no Gemini or real user claims","results":records}
print(json.dumps(out,indent=2))
