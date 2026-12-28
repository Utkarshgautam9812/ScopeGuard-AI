"""Conservative, deterministic semantic checks. No claim of general semantic entailment."""
import re
from datetime import datetime
from decimal import Decimal,InvalidOperation

CONCEPTS={
 "Login / authentication":r"\b(?:login|log in|sign.?in|authentication)\b",
 "Payment / checkout":r"\b(?:payment gateway|online payments?|checkout|Stripe|Razorpay)\b",
 "Search":r"\bsearch\b", "Contact form":r"\bcontact form\b",
 "Registration":r"\b(?:registration|sign.?up)\b", "Notifications":r"\bnotifications?\b",
 "External integrations":r"\b(?:external integrations?|third.party integrations?)\b",
 "Hosting":r"\bhosting\b", "Admin panel":r"\badmin panel\b",
}
NEG=r"\b(?:no|not|never|without|exclude(?:d|s)?|disable(?:d)?|do not|don't|mustn't)\b"
UNCERTAIN=r"\b(?:maybe|possibly|optional|if possible|could|might|perhaps|consider|TBD)\b"

def polarity(text,pattern):
    # Inspect each match in its local comma/conjunction-delimited clause.
    out=set()
    for clause in re.split(r"[;.!?\n]|\b(?:but|however|and)\b",text,flags=re.I):
        if re.search(UNCERTAIN,clause,re.I): continue
        for m in re.finditer(pattern,clause,re.I):
            prefix=clause[:m.start()]
            suffix=clause[m.end():]
            neg=bool(re.search(NEG,prefix,re.I)) or bool(re.match(r"\s+(?:is |are |must be )?(?:not required|excluded|disabled|not needed)",suffix,re.I))
            out.add("excluded" if neg else "required")
    return out

def inspect_findings(items,source,rejected):
    issues=[]; checked=0
    def issue(kind,field,msg,related,severity="block"):
        ids=list(dict.fromkeys(i["id"] for i in related))
        quotes=list(dict.fromkeys(i["quote"] for i in related))
        issues.append({"code":kind,"field":field,"message":msg,"finding_ids":ids,"quotes":quotes,"severity":severity})
    for name,pattern in CONCEPTS.items():
        pos=[]; neg=[]
        for i in items:
            if i["field"] not in ("features","integrations","constraints"): continue
            states=polarity(i["quote"],pattern)
            if states: checked+=1
            if "required" in states: pos.append(i)
            if "excluded" in states: neg.append(i)
        if pos and neg:
            issue("polarity_conflict",pos[0]["field"],f"{name} is both required and excluded. Confirm the intended requirement.",pos+neg)
    # Separate related but logically incompatible constraints. Payment gateway vs explicit external prohibition.
    no_external=[i for i in items if i["field"] in ("integrations","constraints") and "excluded" in polarity(i["quote"],CONCEPTS["External integrations"])]
    gateways=[i for i in items if i["field"] in ("integrations","features") and "required" in polarity(i["quote"],r"\b(?:payment gateway|Stripe|Razorpay)\b")]
    if no_external and gateways:
        issue("dependency_conflict","integrations","External integrations are excluded but a payment gateway is requested. Confirm whether an exception or internal solution is intended.",no_external+gateways)
    # Surface negated findings, even when valid exclusions.
    exclusions=[i["id"] for i in items if re.search(NEG,i["quote"],re.I)]
    return {"issues":issues,"polarity_checks":checked,"exclusions":len(exclusions),"exact_quotes":sum(bool(i["quote"]) and source[i["start"]:i["end"]]==i["quote"] for i in items),"rejected":rejected,"method":"Exact evidence, local concept aliases, clause polarity and selected cross-field dependencies. Not a general entailment model."}

def normalize_value(field,v):
    if field=="deadline":
        for fmt in ("%d %B %Y","%d %b %Y","%Y-%m-%d","%d/%m/%Y","%d/%m/%y"):
            try:return datetime.strptime(v.title(),fmt).date().isoformat()
            except ValueError:pass
    if field in ("budget","scope"):
        try:return format(Decimal(v.replace(",","")).normalize(),"f")
        except InvalidOperation:pass
    return v.casefold()

DEPENDENCIES={
 "deliverable":["scope","features","acceptance","deadline"],
 "features":["integrations","acceptance","budget","deadline"],
 "scope":["features","acceptance","budget","deadline"],
 "deadline":["scope","content","acceptance"],
 "budget":["scope","features","integrations"],
 "design":["constraints","acceptance","deadline"],
 "content":["deadline","acceptance"],
 "integrations":["features","constraints","acceptance","budget","deadline"],
 "acceptance":["features","scope","deadline"],
 "constraints":["design","integrations","acceptance"],
}

def canonical(text):
    return set(re.sub(r"[\s.!;,:]+"," ",x.casefold()).strip() for x in text.splitlines() if x.strip() and x.strip().casefold()!="to be confirmed")
def scope_impact(baseline,proposed,fields):
    changes=[]
    for k,(_,label,_) in fields.items():
        old=baseline.get(k,"To be confirmed"); new=proposed.get(k,"To be confirmed")
        a,b=canonical(old),canonical(new)
        old_open="to be confirmed" in old.casefold() or not a
        new_open="to be confirmed" in new.casefold() or not b
        if a==b and old_open==new_open:continue
        kind="Unresolved" if new_open else "Added" if not a else "Modified"
        # Explicit exclusion is a proposed removal, not silence in a partial request.
        if not new_open and a and re.search(NEG,new,re.I) and not re.search(NEG,old,re.I):kind="Potential removal"
        delta=None
        if k=="scope":
            pattern=r"\b(\d+)\s*[- ]?\s*(pages?|screens?|slides?|products?|revisions?)\b"
            p,q=re.findall(pattern,old,re.I),re.findall(pattern,new,re.I)
            if len(p)==len(q)==1 and p[0][1].lower().rstrip("s")==q[0][1].lower().rstrip("s"):
                delta=f"{int(q[0][0])-int(p[0][0]):+d} {q[0][1].lower().rstrip('s')}(s)"
        if k=="budget":
            p,q=re.findall(r"(₹|INR|USD|\$|€|£)\s*(\d[\d,]*(?:\.\d+)?)",old,re.I),re.findall(r"(₹|INR|USD|\$|€|£)\s*(\d[\d,]*(?:\.\d+)?)",new,re.I)
            canon=lambda x:{"₹":"INR","$":"USD"}.get(x.upper(),x.upper())
            if len(p)==len(q)==1 and canon(p[0][0])==canon(q[0][0]):
                delta=f"{canon(q[0][0])} {Decimal(q[0][1].replace(',',''))-Decimal(p[0][1].replace(',','')):+,.2f}"
        if k=="deadline" and not old_open and not new_open:
            pattern=r"\b(?:\d{1,2}\s+(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|Jun(?:e)?|Jul(?:y)?|Aug(?:ust)?|Sep(?:tember)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\s+\d{4}|\d{4}-\d{2}-\d{2}|\d{1,2}/\d{1,2}/\d{4})\b"
            p,q=re.findall(pattern,old,re.I),re.findall(pattern,new,re.I)
            if len(p)==len(q)==1:
                try:delta=f"{(datetime.fromisoformat(normalize_value(k,q[0]))-datetime.fromisoformat(normalize_value(k,p[0]))).days:+d} calendar day(s)"
                except ValueError:pass
        changes.append({"field":k,"label":label,"kind":kind,"old":old,"new":new,"added":sorted(b-a),"removed":sorted(a-b),"dependencies":[fields[x][1] for x in DEPENDENCIES[k]],"delta":delta,"can_approve":not new_open})
    return {"changes":changes,"notice":"Dependencies are review prompts, not predicted impacts. Missing detail is not a removal; estimates must be supplied by the team."}
