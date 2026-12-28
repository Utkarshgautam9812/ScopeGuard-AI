import unittest
from fastapi.testclient import TestClient
from main import app, local_extract, review, Candidate
from reliability import polarity
client=TestClient(app)
def run(text): return client.post("/analyze",json={"request":text}).json()
def clarify(source,field,text):
    return client.post("/clarify",json={"source":source,"answers":[{"field":field,"text":text,"client_confirmed":True}]}).json()
class Round3Tests(unittest.TestCase):
    def test_clarification_regenerates(self):
        source="Build a website. Deadline ASAP."
        initial=run(source)
        r=clarify(source,"deadline","Deadline: 30 December 2026.")
        self.assertEqual(r["score"], initial["score"]+15)
        self.assertNotIn("deadline",[q["field"] for q in r["questions"]])
        self.assertTrue(r["clarifications"][0]["applied"])
        self.assertTrue(r["source"].startswith(source))
        for i in r["items"]:
            if i["quote"]: self.assertEqual(r["source"][i["start"]:i["end"]],i["quote"])
    def test_conflict_resolution(self):
        r=clarify("Build a 5-page website. Revise to 8 pages.","scope","Build 6 pages.")
        self.assertTrue(r["clarifications"][0]["applied"])
        self.assertNotIn("scope",[i["field"] for i in r["conflicts"]])
        self.assertIn("6 pages",r["brief"]["scope"])
        self.assertTrue(any("6 pages" in s for s in r["checklist"]))
    def test_vague_answer_rejected(self):
        r=clarify("Build a website.","deadline","Maybe next week.")
        self.assertFalse(r["clarifications"][0]["applied"])
        self.assertEqual(r["brief"]["deadline"],"To be confirmed")
    def test_wrong_field_rejected(self):
        self.assertFalse(clarify("Build a website.","budget","Add contact form.")["clarifications"][0]["applied"])
    def test_refuse_unattested(self):
        self.assertEqual(client.post("/clarify",json={"source":"Build a website.","answers":[{"field":"scope","text":"Build 5 pages.","client_confirmed":False}]}).status_code,422)
    def test_contradiction_aliases(self):
        r=run("Build a website. Add login. No authentication.")
        self.assertTrue(any(x["code"]=="polarity_conflict" for x in r["reliability"]["issues"]))
        self.assertNotIn("Add login.",r["checklist"])
    def test_dependency(self):
        r=run("Build a website. No external integrations. Add Stripe payment gateway.")
        self.assertTrue(any(x["code"]=="dependency_conflict" for x in r["reliability"]["issues"]))
        self.assertEqual(r["brief"]["integrations"],"To be confirmed")
    def test_optional_not_conflict(self):
        r=run("No login. Maybe add authentication.")
        self.assertFalse(any(x["code"]=="polarity_conflict" for x in r["reliability"]["issues"]))
    def test_same_date_currency(self):
        r=run("Deadline: 30 December 2026. Deadline: 2026-12-30. Budget ₹20,000. Budget INR 20000.")
        self.assertEqual(r["conflicts"],[])
    def test_partial_negation_conservative(self):
        r=review("No login required.",[Candidate(field="features",quote="login required",status="Confirmed")],"gemini","")
        self.assertEqual(r["items"][0]["status"],"Unclear")
        self.assertNotIn("login required",r["checklist"])
    def test_exact_quote_metrics(self):
        r=run("Build a website. Add search.")
        self.assertEqual(r["reliability"]["exact_quotes"],2)
    def test_impact_delta_and_unresolved(self):
        r=client.post("/impact",json={"baseline":{"scope":"5 pages","budget":"₹20000","deadline":"30 December 2026"},"proposed":{"scope":"8 pages","budget":"INR 35000","deadline":"To be confirmed"}}).json()
        by={x["field"]:x for x in r["changes"]}
        self.assertEqual(by["scope"]["delta"],"+3 page(s)")
        self.assertEqual(by["budget"]["delta"],"INR +15,000.00")
        self.assertFalse(by["deadline"]["can_approve"])
        self.assertIn("Acceptance criteria",by["scope"]["dependencies"])
    def test_impact_normalizes_punctuation(self):
        r=client.post("/impact",json={"baseline":{"features":"Search."},"proposed":{"features":"search"}}).json()
        self.assertEqual(r["changes"],[])
    def test_explicit_removal(self):
        r=client.post("/impact",json={"baseline":{"features":"Login"},"proposed":{"features":"No login"}}).json()
        self.assertEqual(r["changes"][0]["kind"],"Potential removal")
    def test_deadline_delta(self):
        r=client.post("/impact",json={"baseline":{"deadline":"Deadline: 30 December 2026."},"proposed":{"deadline":"Deadline: 27 December 2026."}}).json()
        self.assertEqual(r["changes"][0]["delta"],"-3 calendar day(s)")
    def test_rejected_replacement_preserves_previous(self):
        r=client.post("/clarify",json={"source":"Build a website. Deadline ASAP.","answers":[{"field":"deadline","text":"Deadline: 30 December 2026.","client_confirmed":True},{"field":"deadline","text":"Maybe next week.","client_confirmed":True}]}).json()
        self.assertIn("30 December 2026",r["brief"]["deadline"])
        self.assertFalse(r["clarifications"][-1]["applied"])
    def test_alias_log_in(self):
        r=run("Users must be able to log in. Do not include authentication.")
        self.assertTrue(any(x["code"]=="polarity_conflict" for x in r["reliability"]["issues"]))
    def test_mixed_clarification_not_settled(self):
        r=clarify("Build a website.","deadline","Deadline ASAP. Deadline: 30 December 2026.")
        self.assertFalse(r["clarifications"][0]["applied"])
    def test_interactions_provider_contract(self):
        from unittest.mock import AsyncMock,patch
        import httpx,os
        response=httpx.Response(200,json={"status":"completed","steps":[{"type":"thought","content":[{"type":"text","text":"ignored"}]},{"type":"model_output","content":[{"type":"text","text":'{"items":[{"field":"deliverable","quote":"website","status":"Confirmed"}]}'}]}]},request=httpx.Request("POST","https://example.invalid"))
        ctx=AsyncMock();ctx.__aenter__.return_value.post.return_value=response
        with patch.dict(os.environ,{"GEMINI_API_KEY":"mock-key"}),patch("main.httpx.AsyncClient",return_value=ctx):
            r=client.post("/analyze",json={"request":"Build a website.","use_ai":True}).json()
        self.assertEqual(r["mode"],"gemini")
        args,kwargs=ctx.__aenter__.return_value.post.call_args
        self.assertTrue(args[0].endswith("/interactions"))
        self.assertFalse(kwargs["json"]["store"])
        self.assertEqual(kwargs["json"]["response_format"]["mime_type"],"application/json")
    def test_invalid_field(self):
        self.assertEqual(client.post("/impact",json={"baseline":{"imaginary":"a"},"proposed":{}}).status_code,422)
if __name__=="__main__":unittest.main()
