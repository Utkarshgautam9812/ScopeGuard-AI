# Verification summary

Actual local verification performed during build:

- 15 Python unittest tests passed (including FastAPI TestClient endpoints and mocked Gemini provider).
- Next.js production build completed; compilation, TypeScript checking, static generation and standalone output succeeded.
- Real HTTP API integration passed with production frontend -> FastAPI -> rule-based review.
- AI opt-in without a key returned a labelled fallback.
- Real headless Chromium browser workflow passed: sample loading, evidence review and quote highlighting, brief editing, checklist, Markdown export, questions, baseline save, changed scope, potential conflict warnings, session clearing, responsive mobile width and manual review template.
- Clipboard payload was tested using a browser clipboard stub; verify actual OS clipboard permission on the public site.
- Screenshots are from that actual local browser test. No browser mock was used for analysis; real local frontend/backend requests were made.
- Live Gemini credentials and deployment/Docker runtime were not available for verification. User testing/interviews and participant contributions are not claimed. Printing to PDF was implemented but not exercised in the automated browser smoke test.

Reproduce using README. Test records are in backend-tests.txt, frontend-build.txt, proxy-test.txt and browser-tests.txt. Browser executable provided by a temporary headless Chromium package for local testing; not bundled with this project.
