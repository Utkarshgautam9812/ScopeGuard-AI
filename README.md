# ScopeGuard AI V2.0 — Round 3: The Finish

**From vague requests to validated project commitments.** BriefReady MVP for freelancers and small teams.

ScopeGuard accepts a pasted client request, preserves its wording, reviews evidence, separates confirmed requirements from unresolved decisions, constructs an editable brief and checklist, and prioritises questions. No account or database is required. User approval remains essential.

## Quick start (Windows / macOS / Linux)

Install Node.js 22+ and Python 3.11+. Extract the ZIP, open the extracted `ScopeGuard-AI-V2` directory in VS Code, and use two terminals.

**Terminal 1 — backend (Windows PowerShell):**

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn main:app --host 127.0.0.1 --port 8000
```

On macOS/Linux replace the last commands with:
```bash
cd backend
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
cp .env.example .env
.venv/bin/python -m uvicorn main:app --host 127.0.0.1 --port 8000
```

Set `GEMINI_API_KEY` in backend/.env to a real key obtained from Google AI Studio, and optionally choose a supported model via `GEMINI_MODEL`. Restart the backend after changing environment values. **Do not commit or send your key.** The default model is configurable and its availability depends on account/region/provider. No key is needed for rule-based review. Enable the explicit Gemini opt-in in the UI to exercise live AI.

**Terminal 2 — frontend (Windows PowerShell):**
```powershell
cd frontend
npm.cmd ci
Copy-Item .env.example .env.local
npm.cmd run dev
```
On macOS/Linux:
```bash
cd frontend
npm ci
cp .env.example .env.local
npm run dev
```
Open http://localhost:3000. Backend health: http://localhost:8000/health. Backend Swagger: http://localhost:8000/docs.

## Judge walkthrough

1. Choose **Vague website** or paste your own request; click Analyse request. Rules mode is available without key or sign-in. Gemini requires opt-in and a configured backend.
2. See the score and Confirmed/Unclear/Missing classifications. Click a quote to highlight the original exact wording. Inspect the score calculation.
3. Open Brief; edit fields and checklist items, mark deliverables done, copy, export Markdown or print to PDF.
4. Open Questions; edit and copy the prioritised questions.
5. Open Compare, explicitly acknowledge the initial extracted scope and save the baseline. Paste a revised request (or use Conflicting request), analyse it and return to Compare. Examine changed fields and conflict warnings. The original baseline is not automatically updated.
6. Test the manual template or AI without a configured key for graceful fallback.

## Design and architecture

```mermaid
flowchart TD
 A[Client request in Next.js workspace] --> B[Same-origin Next.js API route]
 B --> C[FastAPI and Pydantic validation]
 C --> D{AI opted in and available?}
 D -->|Yes| E[Gemini structured JSON extraction]
 D -->|No or failed| F[Conservative rule extractor]
 E --> G[Deterministic evidence and field checks]
 F --> G
 G --> H[Potential numeric conflicts and weighted score]
 H --> I[Editable brief, checklist and questions]
 I --> J[Human review and baseline comparison]
```

- **Frontend:** Next.js App Router, React, TypeScript, Tailwind v4 and custom responsive CSS, Lucide icons.
- **Backend:** FastAPI, Pydantic, HTTPX, Python regular expressions, dotenv.
- **AI:** Gemini REST Interactions API with JSON response_format schema and store=false. Pydantic validates returned items. One retry on extraction errors. Keys remain on server.
- **Evidence:** exact case-sensitive contiguous source quote, category cue check, duplicate removal, source offsets, downgrade of optional/vague/negated partial context. We display the source wording itself rather than model paraphrases as facts. This is not a semantic proof engine.
- **Scoring:** 100 total fixed field weights; a field contributes its weight only if it has at least one confirmed statement and no unclear statements. Missing and unclear fields contribute zero. This is a completeness heuristic; inapplicable fields must be explicitly excluded or confirmed and it is not a model confidence score.
- **Conflict detection:** compare multiple page/screen/slide counts, explicit currency budgets, and recognised date forms; flag for review, never automatically resolve. Multiple amounts can refer to separate milestones. Basic scope comparison uses exact field text; V2 Impact normalizes casing and punctuation, compares stated values and lists dependencies. Rephrasing may flag a difference.
- **Storage:** memory-only React session; no database or automatic saving; approved scope version history is in memory only. Refresh clears the draft. Baseline is the reviewed extraction, not edited draft text.
- **APIs:** GET /health; POST /analyze accepts {"request":"text","use_ai":false}. Next.js POST /api/analyze proxies server-to-server.
- **Input bounds:** max 12,000 source characters, AI schema limits, timeouts, no tool calling, no file uploads, no external integrations besides optional AI.

## Testing

```bash
cd backend
python -m unittest discover -s tests -v
cd ../frontend
npm ci
npm run typecheck
npm run build
```

Browser smoke script (start both local services first; clipboard payload is tested using a browser stub, not the operating-system clipboard):
```bash
cd frontend
npm install --no-save playwright
npx playwright install chromium
node tests/smoke.cjs
```
Optional CHROMIUM_PATH points to an existing Chrome/Chromium executable; TEST_URL overrides localhost. See docs/ROUND3_BACKEND_TESTS.txt and docs/ROUND3_BROWSER_TESTS.txt for current run output; older screenshots/logs are V1 evidence only. Round 3 browser launch was blocked by a missing local Chromium executable. Gemini success and failure tests mock the provider, not a live paid call. CI configuration runs backend unit/API tests and frontend production compilation. No user-feedback claim is made.

## Deployment — single Docker service (recommended under time pressure)

This keeps Next.js and FastAPI in one container with the Python API private on loopback; only the frontend listens publicly. The provided Dockerfile uses a multi-stage build. If Docker is available locally:
```bash
docker build -t scopeguard-ai .
docker run --rm -p 3000:3000 --env-file backend/.env scopeguard-ai
```
Open http://localhost:3000.

### Push source to GitHub

Create an empty **public** repository (no pre-created README), then from project root:
```bash
git init
git add .
git commit -m "Build ScopeGuard AI Round 3 V2.0"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/scopeguard-ai.git
git push -u origin main
```
Use your actual repo URL. Do not fake dates/history. Never add .env or API keys. Verify the repo while signed out.

### Deploy to Render

Connect your public repo to a Render Web Service, select Docker runtime and root Dockerfile, and set GEMINI_API_KEY as a secret environment variable and GEMINI_MODEL as the supported model identifier. The optional render.yaml is a Blueprint config; choose an available plan suitable for your budget and event. Render injects PORT; start.sh runs Next.js on that port and FastAPI at internal port 8000. Deploy, wait for a successful build, then copy the public URL. A hosting plan may require payment or have cold starts. **Docker/Render deployment has not been verified in this workspace**; test the deployed link and AI before claiming success.

### Alternative split deployment

Deploy backend from backend/ using `pip install -r requirements.txt` and `uvicorn main:app --host 0.0.0.0 --port $PORT`. Configure its server-side secret/environment. Deploy frontend from frontend/ to Vercel with `BACKEND_URL` set to the public HTTPS backend base URL; rebuild. The backend is then publicly callable; protect the AI budget with hosting-level rate limiting. Set an appropriate request timeout for your deployment. Test both no-key fallback and the opted-in AI path. AI requests can take up to ~50 seconds when retrying.

## Privacy, security and responsible design

In rules mode the request is sent to this application's backend but not Google. In AI mode, the user must opt in to sending the request to Gemini; remove sensitive content first, and review Google's applicable data terms. App code does not persist or log request bodies, but infrastructure/providers may retain operational data under their policies. Clear workspace removes the session data; clipboard/download copies remain under user control. The backend limits AI analyses per instance (12 per minute by default, configurable via AI_REQUESTS_PER_MINUTE) and concurrency (3). This is a rough budget safeguard, not abuse-proof; use provider quotas, hosting-level limits, cost monitoring and infrastructure security for public deployments. No passwords, private keys or credentials should be pasted.

The source request is untrusted text. The system instruction treats it as data and the backend rejects fabricated quotes and ignores unknown fields. Prompt injection and semantic misclassification remain possible. Browser rendering uses escaped React text. Keyboard controls, labels, visible focus and responsive layouts are provided; no formal accessibility audit has been completed.

## Known limitations and changes from Round 1

- Exact quote verification and category/context heuristics are deliberately conservative. Unusual phrasing, non-English requests, relative dates and nested conditions may require manual correction. Field recognition is limited by English rules, including when Gemini is enabled.
- A quote can be real yet semantically misclassified. No complete entailment checker or guaranteed prompt-injection defense exists.
- Fixed weights are not configurable. Multiple values may be legitimate rather than contradictions. Basic baseline diff detects text changes; Impact computes stated numeric/date differences and asks users to assess dependencies and enter effort estimates.
- PostgreSQL/opt-in persistent history deferred. The privacy-first MVP keeps data only in the browser session. The AI failure fallback is a clearly labelled rule-based draft plus a manual template rather than synthetic AI output.
- No live Gemini credential, public V2 deployment, user-interview evidence or independent contribution record is supplied by this build. Verify provider, deployment and user testing before submitting.
- PDF export uses the browser's print-to-PDF functionality, not a server PDF service.

## Round 3 commitments (implemented in V2; see extensions below)

1. Interactive Client Clarification Engine: collect answers with supporting source evidence, update statuses and regenerate score/brief.
2. Scope Change Impact and Approval System: requirement-level impact/dependencies, potential timeline/effort implications, explicit approval/rejection and version history.
3. Advanced Requirement Reliability Engine: semantic consistency checking, cross-requirement contradictions, improved negation handling and a diverse automated evaluation suite.

See docs/ROUND2_SUBMISSION.md for the form preparation checklist and AI disclosure. No claim of team contribution should be made until members verify what they actually did.


## Round 3 extensions
See [change report](docs/ROUND3_CHANGES.md) and [demo walkthrough](docs/ROUND3_DEMO.md).
- Clarify: record a field-specific, explicitly client-confirmed response and regenerate the review. The original source remains visible; this is local rules reassessment.
- Impact: save baseline under Compare, analyse a revised request, calculate impact, record explicit approve/reject decisions, then commit a new session version. Export JSON history. Unresolved fields cannot be accepted; no implied approval from missing text.
- Reliability: inspect local semantic alias/polarity conflicts, cross-field checks and exact evidence metrics.
- GET /health; POST /analyze; POST /clarify (source + ordered answers with field/text/client_confirmed); POST /impact (baseline + proposed field map). Next proxies /api/analyze and /api/v2/clarify, /api/v2/impact. Use backend Swagger for schemas.

### Updated verification
```bash
cd backend
python -m unittest discover -s tests -v
python evaluation/evaluate.py
cd ../frontend
npm ci
npm run typecheck
npm run build
# Start the two services in other terminals; optional browser testing:
npm install --no-save playwright
npx playwright install chromium
node tests/round3.cjs
node tests/smoke.cjs
```
Actual Round 3 logs are named ROUND3_*. Historical V1 logs/screenshots are preserved separately. No new live deployment or real user testing is claimed.
