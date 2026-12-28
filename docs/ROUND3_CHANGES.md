# ScopeGuard AI V2.0 – The Finish

## Scope and provenance
V1.0 source was copied from the original Round 2 workspace. The user supplied confirmation that the Round 3 build window was open before development of this separate V2 copy. This is not a Git commit history or verification of the official event date. Do not overwrite the existing public Round 2 deployment until V2 passes local and public checks.

The initial Round 2 source, documentation and tests are reused and disclosed. They are not new Round 3 work. Significant ChatGPT assistance generated the V2 source, tests, evaluation fixtures and documentation. The team must report actual contributions and must not claim generated test evidence as a participant's independent work. The Round 2 screenshots are historical. Round 3 screenshots, if present, are local automated-browser captures, not public deployment evidence.

## Three committed improvements

1. **Interactive clarification engine**: /clarify recomputes the local review from original source + ordered, user-attested field answers (up to 20). Each answer must have explicit, relevant, settled evidence. Invalid answers remain logged and cannot replace the earlier accepted evidence. A new accepted answer replaces the selected field only; source and answer record preserved. Regenerates readiness, brief, checklist and questions. The UI supports the review workflow and draft export. This is not client identity verification or a client messaging system. Clarification resets extraction to local rules to avoid sending answers externally; draft edits are regenerated.
2. **Scope change impact and approval**: /impact compares normalized field text, identifies added/modified/unresolved/potential-removal fields, lists dependency review prompts and computes stated page, budget and date differences where comparable. User enters their own extra-effort estimate and timeline/approval rationale; no fictional estimates. Unresolved fields cannot be approved. Approve/reject each change, commit a session version, merge only accepted fields into baseline, retain rejected fields, export version-history JSON. No persistent storage or authenticated client approvals.
3. **Advanced requirement reliability**: exact evidence and wrong-field checks from V1 plus concept synonym and clause polarity checks, selected cross-field dependencies, identical date and currency normalization, and visible consistency findings. Conflicts downgrade affected items. Evaluation fixtures and evaluator in backend/evaluation; actual before/after fixture results in docs/ROUND3_EVALUATION*.json. Synthetic rule-only cases are development tests, not production or real-user accuracy. The alias gap was exposed by evaluation and fixed.

## Responsible design and limits
No accounts or database; refresh/clear clears all state. AI toggle controls optional request processing to Google, not the local backend. Keep keys server-side; do not paste confidential client information. Gemini Interactions API configuration follows https://ai.google.dev/gemini-api/docs/get-started ; the model is configurable and must be tested with the team's credential. No paid/real Gemini request was made in V2 local validation. Version decisions are user attestations, not legal contracts. Dependency mapping is a heuristic; exact quote checks and short concept aliases do not prove semantic entailment, multilingual accuracy, exhaustive negation or all dependencies. Field differences may reflect paraphrasing. Date normalization assumes day/month/year for slash dates. User-entered estimates are not generated estimates.

## Test and submission evidence
Use the actual logs in docs/ROUND3_*. No user interviews, production latency, public V2 deployment or real client approvals are claimed. Do not reuse the V1 live URL as proof of V2 until you deploy V2 and test in incognito. Test Gemini, hardware/browser clipboard, print/PDF and public deployment with your actual setup. Gather real teammate testing and record contributions truthfully before final submission.


## Verification status (local workspace)
- 35/35 backend unittest cases passed, including 20 new V2 cases and 15 V1 regressions; mocked Interactions response contract included.
- Synthetic evaluation: 19/20 complete cases, 26/27 field assertions and 5/6 conflict recall before alias correction; 20/20, 27/27 and 6/6 afterwards (same development fixture set, not an independent holdout).
- Next.js production build and TypeScript checking completed.
- Production frontend proxy exercised over real HTTP for review, clarification, impact and reliability; see ROUND3_PROXY_TESTS.txt.
- Browser automation scripts are provided but browser launch was blocked because the Chromium binary is absent from this workspace; no successful V2 browser or screenshot evidence is claimed. Run both browser scripts on your machine and collect live deployment screenshots after publishing. Docker/Render not exercised here.
