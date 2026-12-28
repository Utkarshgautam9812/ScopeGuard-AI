# Round 2 handoff checklist

This document is a preparation guide, not a finished submission. Update all claims after testing the published product. Never submit placeholder links or declare tests that you did not perform.

## Before the deadline

- [ ] Confirm event name, exact Round 1 team name and leader email against the original registration.
- [ ] Launch the backend with a real Gemini API key stored as a secret; run the local test walkthrough and verify an analysis labelled Gemini + rules.
- [ ] Push source code to a public GitHub repo; include actual development history and disclose AI assistance.
- [ ] Deploy the working product. Verify the live product in an incognito window: paste requests, opt into AI, run a conflict case, editable brief and copy, baseline comparison, mobile view.
- [ ] Gather genuine usability feedback from available freelancers or small delivery teams. Record method, date, observations and actual changes.
- [ ] Produce the updated PDF from actual shipped features, screenshots (prefer public URL captures), real test evidence, changes, limitations, three confirmed Round 3 commitments and real team contributions.
- [ ] Upload updated PDF to Google Drive; set **Anyone with the link / Viewer**.
- [ ] Verify live URL, repo and Drive PDF in a private browser window, then fill submission only once as team leader.

## Form field suggestions — verify against deployed build before using

Completed features (one per line):
- Single pasted request and preserved source wording
- Confirmed, Unclear and Missing review with evidence highlighting
- Weighted readiness score and coverage breakdown
- Potential conflicts for multiple scope counts, budgets and date values
- Approved baseline and revised scope comparison
- Editable brief and deliverables checklist
- Prioritised, editable client questions
- Clipboard copy, Markdown export and browser print/PDF
- Opt-in Gemini structured extraction with deterministic checks (list only if live configured and tested)
- Clearly labelled rules mode and manual template
- Responsive, session-only workspace

Technology details: Next.js, TypeScript, React, Tailwind, FastAPI, Pydantic and HTTPX. A schema-constrained Gemini request (when enabled) provides quote candidates. Deterministic checks reject missing/wrong-field source phrases and flag ambiguous or conflicting values. The system computes score from fixed field weights and stores baseline/draft in session memory; human review precedes baseline approval. Next.js proxies the Python API; model credentials stay server-side.

Changes: PostgreSQL deferred (session-only privacy design); fallback now includes limited deterministic rule extraction plus a blank manual template. Browser print/PDF and Markdown added to support document handoff. No fabricated interviews or user feedback.

Known limitations: limited semantic and language coverage, potential false conflict flags, fixed weights, no persistent history, no cost/effort impact estimation yet. List any actual live issues discovered. Live Gemini path and deployment still need verification if not completed.

## AI and reuse disclosure

Significant assistance: ChatGPT generated the initial source implementation, interface, tests and documentation after the team leader confirmed the build window was open. The team should independently review, run, modify, deploy and verify the code. Runtime extraction optionally uses Google Gemini. Dependencies include Next.js, React, Tailwind CSS, Lucide, FastAPI, Pydantic, HTTPX, Uvicorn and python-dotenv with their respective licences. No prebuilt third-party application template or reused project source was supplied. Disclose any additional templates, tools, code and services actually used by the team.

Team contribution fields: Utkarsh Gautam (leader), Anubhav Mitra, Shreya Bansal, Harshikha Chauhan are the names in the proposal. That document specified *planned* roles only; replace with truthful actual contributions for Round 2. Do not infer or fabricate work.

## Proposed PDF structure
1. Cover and exact team details
2. Problem and target users, Round 1 problem evidence with original attribution
3. Working workflow and screenshots
4. Completed features and three Round 1 improvements
5. Architecture and technical decisions
6. Changes from Round 1, testing/feedback, limitations
7. Privacy, security, accessibility and human oversight
8. Round 3 commitments, verified links and actual contributions/AI disclosure
