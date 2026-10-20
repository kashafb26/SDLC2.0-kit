# Test Plan: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | TEST-PLAN-PORT-27 |
| Project | my-portfolio (`sample-portfolio`, Next.js) |
| Version / Status | 0.1 · Draft — pending QA and owner review. Written in a non-interactive run: the clarifying questions in §14 were not answered, so the plan uses the assumptions in §13 |
| Date | 2026-10-20 |
| Prepared by | Generated with Claude, to be reviewed by Kashaf B. |
| Traces to | BRD-PORT-27 v0.1 (Draft, pending stakeholder review) · SDD-PORT-27 v0.1 (Draft, pending review; ADR-01–ADR-04 `Proposed`) · EST-PORT-27 v0.1 (Draft, for team refinement) · BACKLOG-PORT-27 v0.1 (Draft, for team refinement) · STD-sample-portfolio v0.1 (Draft; every `STD-TST-*` rule `Proposed`) |

**All five inputs are drafts.** Every architecture decision this plan tests against (Route Handler + Apps Script relay + Google Sheet + `MailApp`, Turnstile + honeypot) is still `Proposed`. If ADR-01 falls back to Option 4 (Apps Script only), the API-level part of §3 and RA-01/RA-02 must be re-planned (A-01, Q-17).

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-20 | Claude (draft) | Initial plan from BRD/SDD/EST/BACKLOG-PORT-27 v0.1 and STD-sample-portfolio v0.1. Codebase checked: no test framework, no test folders, no CI, no `.env.example` |

**Approvals** (once approved, the `RA-`, `ENV-`, `TD-`, `EC-` and `XC-` IDs are permanent; revisions append IDs and mark dropped ones `Withdrawn`)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| Kashaf B. | Product owner, developer and tester (A-02) | Pending | |

## 2. Scope

### 2.1 In Scope

| Priority | Stories (BACKLOG) | BRD requirements | Notes |
|---|---|---|---|
| Must | STORY-01 (stored), STORY-02 (owner email), STORY-03 (auto-reply), STORY-04 (honeypot), STORY-05 (bot check), STORY-06 (feedback), STORY-11 (release + spam measurement) | FR-01, FR-03, FR-04, FR-05, FR-07, FR-08, FR-10, FR-11, FR-15 · AC-01.1–AC-01.4, AC-02.1–AC-02.3, AC-03.1–AC-03.3, AC-04.1, AC-04.2, AC-04.5 | AC-01.4 is measured after release (§5); it is not a go/no-go gate |
| Should | STORY-07 (no duplicates), STORY-08 (field errors), STORY-10 (privacy note + retention) **conditional** | FR-02, FR-06, FR-09, FR-12, FR-13 · AC-04.3, AC-04.4 | STORY-10 is Blocked on BACKLOG Q-05. Its tests are withdrawn if the story is withdrawn (A-03) |
| Could | STORY-09 (optional phone) **conditional** | FR-14 · AC-05.1, AC-05.2 | Blocked on BACKLOG Q-04 / BRD Q-05 (A-03) |
| NFRs | — | NFR-01 Cost, NFR-02 Usability, NFR-03 Security, NFR-04 Accessibility, NFR-05 Privacy, NFR-06 Reliability, NFR-07 Deliverability, NFR-08 Performance, NFR-09 Consistency | Targets in §3.2. Several are `TBD` |
| Enablers / design rules | ENB-01 (Turnstile config), ENB-02 (COMP-03 validation), SDD §7.3 rules (size guard, hostname allow-list, formula-injection escaping, auto-reply rate limit, dedupe) | — | The BRD has no `RULE-`/`TR-` IDs, so these SDD rules are traced in §5.3 |
| Regression | Contact section renders and the page still loads in light and dark themes | — | Smoke only. The other sections are unchanged (SDD §10) |

### 2.2 Out of Scope

These are excluded by the BRD §5.2 and SDD §2.3:
- Paid backend, database server or paid SaaS plan.
- An admin UI for submissions. The Google Sheets UI is used instead, so its sort, filter and CSV export are only smoke-checked for AC-03.3.
- CRM integration, lead scoring and routing.
- Changes to Header, About, Services, Work, Footer and Navbar, including the known defects listed in STD §16 (e.g. the mobile menu `16erm` bug and the empty Footer links). They are not tested here, and failures found there are not PORT-27 defects.
- Multi-language form or auto-reply.
- Web3Forms behaviour. It leaves the form path (ADR-01). The only exception is the rollback check (STORY-11 AC-2), which confirms the previous deployment still submits.

Undecided items are **not** out of scope. They are in §14: phone field, retention/privacy wording, proactive failure alerts (NFR-06 gap), automated test tooling.

## 3. Test Approach

The repo has **no test framework, no test folders and no CI** (codebase: `package.json` has only `dev`/`build`/`start`/`lint`). STD-TST-01..07 propose Vitest + React Testing Library and Playwright, but all are `Proposed` (STD Q-06). The backlog's Definition of Done runs story ACs as **scripted manual runs on Vercel Preview** until a tooling decision is made (BACKLOG A-05, Q-07). This plan recommends a split (Q-01): automate the cheap, deterministic levels (unit, component, route-handler API) and keep the live-integration E2E runs (real Sheet, real inboxes) scripted and manual. If Q-01 is answered "no automation", every row marked *Proposed* below becomes a scripted manual check at E2E level and XC-09 changes to recorded manual evidence.

### 3.1 Test Levels

| Level | What it proves | Tool (source) | Owner | Automated? |
|---|---|---|---|---|
| Unit | COMP-03 `validateSubmission` rules and boundaries (required, trim, lengths, email and phone patterns) | Vitest (STD-TST-01, **Proposed — Q-01**) | Dev | Yes, if Q-01 is approved |
| Component | COMP-01 states (idle/invalid/sending/success/error), disabled button + `aria-busy`, error-code → message mapping, input kept on error, `submissionId` reuse, no-token prompt, focus on first invalid field, `role="status"` region. `window.turnstile` and `fetch` stubbed | Vitest + React Testing Library + jsdom (STD-TST-01/02/05, **Proposed — Q-01**) | Dev | Yes, if Q-01 is approved |
| API (route handler) | COMP-02 contract (API-01): every status code (200/400/403/413/500/502/503), honeypot short-circuit (no downstream calls), siteverify parameters and hostname allow-list, fail-closed, 10 s relay timeout, partial success, one no-PII log line per request. Calls the exported `POST(request)` with `fetch` mocked for API-02/API-03 | Vitest, node environment (STD-TST-01, **Proposed — Q-01**) | Dev | Yes, if Q-01 is approved |
| Relay contract (integration) | COMP-04/COMP-05 (API-02, API-04) against the **test** Apps Script deployment: secret check, `BAD_REQUEST`, column order, formula-injection escaping, dedupe, store-first ordering, outcome columns, auto-reply rate limit and re-check, concurrency, retention purge | `curl` scripts + inspection of the test Sheet and the Apps Script execution log (no new dependency; Apps Script can't run in the repo's tooling, SDD R-07) | Dev | Scripted manual |
| E2E (live) | Story ACs and FLOW-01/02/03 on Vercel Preview with the real test relay, test Sheet and test mailboxes: storage, emails, deliverability, bot rejection, feedback, duplicates, field errors | Scripted manual runs, role/label-first steps (BACKLOG DoD, A-05). Evidence (screenshots, Sheet rows, email headers) attached to each E2E issue | QA (owner, A-02) | No (manual) |
| E2E (UI journeys, mocked API) | Fast regression of AC-04.x journeys in a real browser with `/api/contact` mocked by `page.route` | Playwright (STD-TST-03/06, **Proposed — Q-01**) | Dev | Optional; recommended only if Q-01 adopts Playwright |
| Static / config checks | NFR-03 secrets (repo and client bundle), env var exposure, Script Properties, Sheet sharing, free-plan configuration (NFR-01), `npm run lint`, `npm run build`, `npm audit --omit=dev` | `git grep`, search of `.next/static`, Vercel/Cloudflare/Google consoles, npm (existing) | Dev | Partly (lint/build/audit in CI if Q-02 is approved) |
| Manual / exploratory | Accessibility with keyboard and VoiceOver, light/dark visuals, browser autofill vs honeypot, one time-boxed exploratory session on abuse and odd input | Browser, VoiceOver, contrast checker; axe browser extension **Proposed — Q-14** | QA | No |
| Post-release monitoring | AC-01.4 spam reduction, NFR-02 real-world challenge rate, Gmail quota | Turnstile analytics, Submissions Sheet review, Vercel runtime logs (SDD §8 Observability) | Owner | No |

**Which level gives the evidence.** Error paths that are hard to cause on Preview (siteverify unreachable → 503, hostname mismatch → 403, relay timeout → 502) are proven at the API level with mocked `fetch`. E2E then checks only the user-visible result of one representative failure (BACKLOG TASK-06.3). Behaviour inside Apps Script (dedupe, rate limit, store-first ordering) can only be proven at the relay-contract level.

### 3.2 Non-Functional Testing

Only the NFRs in BRD §10. Targets come from the BRD or SDD, or are `TBD`.

| NFR | Type | Target (source) | Method / tool | Level |
|---|---|---|---|---|
| NFR-01 | Cost | $0: free tiers only, no paid backend (BRD NFR-01; EST §7: Vercel Hobby, Turnstile Free, Google consumer services) | Configuration and billing review of Vercel, Cloudflare and Google: free plan, no paid add-on, no new npm runtime dependency (SDD §13) | Review (release check) |
| NFR-02 | Usability (friction) | "No mandatory visible interaction for the majority of genuine visitors" (BRD NFR-02). **Measurable threshold TBD (Q-06)** | Pre-release: always-pass test key on Preview, real site key on `localhost` (allowed by SDD §9), and a typical-browser run with no puzzle shown. Post-release: Turnstile analytics for the interactive-challenge share | E2E + monitoring |
| NFR-03 | Security (secrets, abuse) | No secrets in the repo or in client code except `NEXT_PUBLIC_TURNSTILE_SITE_KEY` (BRD NFR-03, SDD §8–§9) | `git grep` for key values, `access_key` and the relay URL. Search the production client bundle (`.next/static`) for server env names and values. Review the env var list (no `NEXT_PUBLIC_` on secrets). Check that Script Properties hold the secret and owner email. Direct-call tests: relay without secret, API-01 without token | Static + relay contract + API |
| NFR-04 | Accessibility | WCAG 2.1 AA for the form, widget and status messages (BRD NFR-04). The standards cite WCAG 2.2 AA basics (STD §11), so the conflict is Q-14 | Component asserts ARIA (`aria-invalid`, `aria-describedby`, `role="status"`, `aria-busy`). Manual keyboard-only pass and VoiceOver announcements (BACKLOG TASK-06.4). Contrast ≥ 4.5:1 for status panels and field errors in both themes. Automated scan with axe **Proposed (Q-14)** | Component + manual |
| NFR-05 | Privacy | Privacy note shown. Stored data accessible only to the owner. Retention per agreed period (BRD NFR-05, §11; default 24 months is an assumption, BRD Q-07) | Check Sheet sharing settings. Check privacy-note presence and wording. Purge test with backdated rows (TD-08). Check for no PII in Vercel logs (API-level assertion on the log line) and in the Apps Script execution log | Review + relay contract + E2E (partly conditional on STORY-10) |
| NFR-06 | Reliability | Notification, storage and auto-reply succeed for every valid submission. A failure of any one is detectable by the owner (BRD NFR-06). "Detectable" = the Sheet outcome columns (SDD §7.1). **No proactive alert is designed (gap, Q-08)** | Fault injection: relay unreachable → 502, no emails. Owner email failure via an invalid `OWNER_EMAIL` on the test deployment → row `failed` + `error`. Partial success → visitor sees success. Store failure → no emails | API + relay contract + E2E |
| NFR-07 | Deliverability | Auto-reply not flagged as spam by major providers (BRD NFR-07). Sent from the authenticated Gmail sender (SDD ADR-04) | Auto-reply to two external test mailboxes (Gmail + one non-Gmail) lands in the inbox. Headers show SPF/DKIM/DMARC `pass`. Repeated in the production smoke (XC-11) | E2E (sampled) |
| NFR-08 | Performance | "Not noticeably slow" page load (BRD NFR-08). **Numeric target TBD (Q-05)** | Code review: Turnstile loaded with `next/script` `lazyOnload` (SDD ADR-02). Network panel: no render-blocking request to `challenges.cloudflare.com`. Lighthouse (Chrome DevTools, no new dependency) before and after the change on the same URL type, compared against the Q-05 target | Review + manual measurement |
| NFR-09 | Consistency | New UI states match the light/dark theme and Tailwind styling (BRD NFR-09) | Visual check of every status, field-error and widget state in light and dark at mobile and desktop widths (STD DoD). Widget theme follows `isDarkMode` | Manual |

No compatibility or load NFR exists in the BRD, so none is planned. The browser list for E2E (A-10) is a test-coverage choice, not an NFR. Load is bounded by free-tier quotas (about 50 accepted submissions a day, EST INF-04) and is not load-tested.

## 4. Risk-Based Prioritisation

Depth key:
- **Full:** all relevant levels, negative and boundary cases, automated where tooling allows.
- **Medium:** main paths and key negatives.
- **Smoke:** one happy path and one obvious negative.

| ID | Risk area | Covers (FR / AC / NFR / COMP / API / FLOW) | Likelihood | Impact | Depth |
|---|---|---|---|---|---|
| RA-01 | **Bot-check gate**: Turnstile widget lifecycle, server `siteverify`, honeypot, fail-closed, hostname allow-list, FLOW-03 interactive path | FR-01, FR-02, FR-03, FR-04 · AC-01.1, AC-01.2, AC-01.3 · STORY-04 AC-3, STORY-05 AC-4 · NFR-02, NFR-08 · COMP-01, COMP-02, API-01, API-03 · FLOW-02, FLOW-03 | **High**: new technology for the repo, ADR-02 `Proposed`, WI-04/WI-12 Low confidence, Preview-hostname design gap (EST Q-09) | **High**: Must. Spam that gets through uses the email quota and allows auto-reply abuse (BRD R-02). A false positive silently loses a genuine enquiry (SDD R-06) | **Full** |
| RA-02 | **Relay, storage and ordering**: shared secret, store-first ordering, column contract, formula injection, dedupe, concurrency lock, partial success, 502 mapping | FR-03, FR-08, FR-09, FR-12 (backstop), FR-15 · AC-03.1, AC-03.2, AC-03.3, AC-04.3 (relay part) · STORY-04 AC-2, STORY-07 AC-2 · NFR-06 · COMP-02, COMP-04, COMP-05 · API-02 · FLOW-01 | **High**: Apps Script is new, outside the repo tooling, deployed by hand. WI-05/WI-06 Low confidence. 302-redirect behaviour (SDD R-03) | **High**: Must. Losing an enquiry, storing visitor PII wrongly, or a relay reachable without the secret | **Full** (relay-contract level for the Apps Script logic) |
| RA-03 | **Emails**: owner notification and auto-reply content, reply-to, rate limit, server re-check, deliverability, quota | FR-05, FR-06, FR-07, FR-15 · AC-02.1, AC-02.2, AC-02.3 · STORY-02 AC-1–AC-3 · NFR-06, NFR-07 · COMP-04 · API-04 · ADR-04 | **Med–High**: ADR-04 `Proposed`. Deliverability is provider-dependent. Shared ~100 recipients/day Gmail quota | **High**: Must. Public commitment ("2 business days") in the owner's name. The auto-reply can be used to send email to third parties | **Full** |
| RA-04 | **Form feedback and state machine**: success, error mapping per status code, offline/timeout, input kept, double-submit, retry with the same `submissionId`, server field errors | FR-10, FR-11, FR-12, FR-13 (UI) · AC-04.1, AC-04.2, AC-04.3, AC-04.4 · STORY-07 AC-2, STORY-08 AC-2 · COMP-01 · API-01 errors · SDD §7.2 | **Med**: familiar stack, but a full rewrite of `Contact.jsx`, which today has no `try/catch` (codebase) | **High**: FR-10/FR-11 Must. A stuck "Sending…" or lost input loses the enquiry | **Full** for error paths; Medium for cosmetics |
| RA-05 | **Shared validation rules** (COMP-03 used by client and server) | FR-13, FR-14 (phone rule), FR-15 · AC-04.4 · ENB-02 · SDD §7.1 limits | **Low**: pure functions, WI-02 High confidence | **Med**: client/server drift shows wrong messages or lets bad addresses through to the relay | **Medium**, with boundary values (cheap at unit level) |
| RA-06 | **Accessibility and theme consistency** | AC-04.5 · NFR-04, NFR-09 · honeypot hidden from assistive tech (TASK-04.1) · widget keyboard operability | **Med**: the current form fails a11y basics (STD §16: placeholder-only inputs, unannounced status) | **Med**: Should NFRs, but an inaccessible form blocks some visitors completely | **Medium** |
| RA-07 | **Secrets and configuration across environments** | NFR-03 · ENB-01 · SDD §9 env vars and Script Properties · TASK-01.4, TASK-11.1 AC-2 | **Med**: five env vars × three environments plus Script Properties, set by hand | **High**: a leaked secret allows direct relay calls and email abuse | **Full** (as checks, not test cases) |
| RA-08 | **Privacy and retention** *(conditional: STORY-10)* | NFR-05 · STORY-10 AC-1, AC-2 · COMP-05 sharing, COMP-06 purge | **Low–Med**: COMP-06 is new, and a bad purge could delete current rows | **Med**: PII held longer than stated, or the header/current rows deleted | **Medium** |
| RA-09 | **Optional phone field** *(conditional: STORY-09)* | FR-14 · AC-05.1, AC-05.2 · COMP-03 phone rule | **Low** | **Low**: Could | **Smoke** plus phone-rule boundaries at unit level |
| RA-10 | **Release, rollback and outcome** | AC-01.4 · STORY-11 AC-1, AC-2 · NFR-01 · OBJ-01 · SDD §9 rollout and rollback | **Med**: owner-only manual production steps (EST R-06). No spam baseline yet (BRD R-07) | **Med**: a failed release can be rolled back instantly while the Web3Forms key is still valid | **Medium**: production smoke, rollback check, post-release measurement |

## 5. Traceability Summary

Level abbreviations: **U** unit · **C** component · **API** route-handler API · **RC** relay contract · **E2E** live E2E on Preview · **M** manual/exploratory · **S** static/config check · **PR** production smoke · **MON** post-release monitoring.

### 5.1 BRD acceptance criteria and derived story ACs

| Requirement | Risk area | Levels | Notes |
|---|---|---|---|
| AC-01.1 | RA-01, RA-02 | API, RC, E2E | Honeypot part (STORY-04): API proves no siteverify or relay call. Bot-check part (STORY-05): always-fail key → 403. E2E confirms the Sheet and the owner and visitor inboxes are unchanged |
| AC-01.2 | RA-01 | C, E2E, PR | On Preview "no puzzle" is simulated by the always-pass test key (A-04). The real managed challenge is checked on `localhost` with the real site key and in the production smoke. "Typical case" threshold: Q-06 |
| AC-01.3 | RA-01 | API, E2E | API: missing token, rejected token, expired/spent token, hostname not allowed → 403; siteverify down → 503. E2E: direct `curl` POST to Preview without a token → 403 |
| AC-01.4 | RA-10 | MON | **Not testable before release.** Measured ≥ 2 weeks after W7 from Turnstile analytics and Sheet review against the baseline. Baseline and target are TBD (Q-07). This is a PORT-27 closure criterion, not a go/no-go gate |
| AC-02.1 | RA-03 | RC, E2E, PR | `x@example.com` can't receive mail, so delivery is tested with dedicated test mailboxes (TD-01, Q-04). "Within a few minutes" is proposed as ≤ 5 min (BACKLOG TASK-03.3), confirmation in Q-09. Content: name, "within 2 business days", message copy ≤ 500 chars (SDD A-09) |
| AC-02.2 | RA-03 | RC, E2E | RC: `replyTo = OWNER_EMAIL`. E2E: a reply from the visitor test mailbox arrives in the owner test inbox |
| AC-02.3 | RA-01, RA-03 | API, RC, E2E | API: rejected requests never call the relay. RC: append failure → no emails; re-check failure → `autoReply = skipped`. E2E: no auto-reply 5 min after a rejected submission |
| AC-03.1 | RA-02 | RC, E2E | Row has every §7.1 field in order; `submittedAt` is server UTC time |
| AC-03.2 | RA-02 | E2E | Delete the owner email; the row is still in the Sheet |
| AC-03.3 | RA-02 | M | Google Sheets sort, filter and CSV export (no build work, SDD ADR-03). Smoke depth |
| AC-04.1 | RA-04 | C, E2E | Success panel, form cleared, new `submissionId` |
| AC-04.2 | RA-04 | C, E2E | C: `fetch` rejects, and the 15 s timeout with fake timers. E2E: browser offline (DevTools). Checks: error panel, `mailto:` fallback, input kept, not stuck on "Sending…" |
| AC-04.3 | RA-04, RA-02 | C, RC, E2E | C: second click sends no request. RC: repeated `submissionId` → `duplicate:true`, no new row or email. E2E: double click; retry after a forced client timeout |
| AC-04.4 | RA-05, RA-04 | U, C, API, E2E | U: rules and boundaries. C: message under the field and focus moved. API: `400 VALIDATION` + `fields`. E2E: each required field empty, invalid email |
| AC-04.5 | RA-06 | C, M | C: `role="status"` + `aria-live="polite"`. M: VoiceOver announces success, error and the verification prompt |
| AC-05.1 *(conditional)* | RA-09 | U, API, E2E | Blank phone accepted, `phone` cell empty |
| AC-05.2 *(conditional)* | RA-09 | RC, E2E | Phone appears in the row and the owner email (TD-03) |
| STORY-02 AC-1 (owner email content) | RA-03 | RC, E2E | Subject "New portfolio enquiry from <name>", all fields, full message |
| STORY-02 AC-2 (reply-to visitor) | RA-03 | E2E | |
| STORY-02 AC-3 (owner email fails → row `failed`) | RA-03, RA-02 | RC | Fault injection: invalid `OWNER_EMAIL` on the test deployment (BACKLOG TASK-02.2) |
| STORY-04 AC-2 (relay without secret) | RA-02, RA-07 | RC | Missing and wrong secret → `UNAUTHORIZED`, nothing stored or sent |
| STORY-04 AC-3 (autofill leaves honeypot empty) | RA-01 | M | Chrome, Safari, Firefox autofill (BACKLOG TASK-04.4), plus one password manager. Silent-drop false positives are invisible to the visitor, so this check is mandatory |
| STORY-05 AC-4 (FLOW-03 interactive challenge) | RA-01 | C, E2E | C: no token → prompt shown and announced, no request sent. E2E: force-interactive test key, completed with the keyboard only |
| STORY-07 AC-2 (retry reuses `submissionId`) | RA-04, RA-02 | C, RC, E2E | |
| STORY-08 AC-2 (server field errors shown like client ones) | RA-04 | C, API | The browser can't produce this case once client validation matches the server, so the UI is proven with a mocked `400 VALIDATION` (C) and the server with a direct request (API/`curl`) |
| STORY-10 AC-1 (privacy note) *(conditional)* | RA-08 | E2E | Wording per BRD Q-07 / BACKLOG Q-05 |
| STORY-10 AC-2 (retention purge) *(conditional)* | RA-08 | RC | Backdated rows 23 and 25 months (TD-08). The header row is never deleted |
| STORY-11 AC-1 (production smoke) | RA-10 | PR | One real submission: row, owner email, auto-reply (not spam). The test row is deleted afterwards |
| STORY-11 AC-2 (rollback) | RA-10 | PR | Confirm the previous production deployment is available in Vercel. Submit once on its immutable deployment URL to prove the Web3Forms key still works (Web3Forms is otherwise out of scope) |

### 5.2 Non-functional requirements

| Requirement | Risk area | Levels | Notes |
|---|---|---|---|
| NFR-01 Cost | RA-10 | S | Not testable by execution. Verified by configuration and billing review (XC-13) |
| NFR-02 Usability | RA-01 | E2E, PR, MON | Pre-release evidence is simulated with test keys. Real-world proof comes from monitoring (Q-06) |
| NFR-03 Security | RA-07, RA-02, RA-01 | S, RC, API | XC-05 |
| NFR-04 Accessibility | RA-06 | C, M | WCAG 2.1 AA (Q-14 for 2.1 vs 2.2 and for axe) |
| NFR-05 Privacy | RA-08 | S, RC, E2E, API | Sharing settings and no-PII logs apply always. Note and purge are conditional on STORY-10 |
| NFR-06 Reliability | RA-02, RA-03 | API, RC, E2E | Proactive alerting is not designed (gap, Q-08). Only Sheet-column detectability is tested |
| NFR-07 Deliverability | RA-03 | E2E, PR | Sampled on two providers. It can't be guaranteed for all providers |
| NFR-08 Performance | RA-01 | S, M | Target TBD (Q-05). Until it is answered, only "script is not render-blocking" is pass/fail |
| NFR-09 Consistency | RA-06 | M | Screenshots in light and dark, mobile and desktop |

### 5.3 Functional requirements and SDD design rules

The BRD has no `RULE-` or `TR-` IDs (SDD §3). The FRs and the SDD §7.3 enforcement rules stand in for them.

| Requirement / rule | Risk area | Levels | Covered via |
|---|---|---|---|
| FR-01, FR-03, FR-04 | RA-01 | API, RC, E2E | AC-01.1, AC-01.3 |
| FR-02 | RA-01 | C, E2E | STORY-05 AC-4 |
| FR-05, FR-06 | RA-03 | RC, E2E | AC-02.1, AC-02.2. Exact wording: Q-06 of the BRD (A-12) |
| FR-07 | RA-03 | RC, E2E | STORY-02 AC-1–AC-3 |
| FR-08, FR-09 | RA-02 | RC, E2E, M | AC-03.1–AC-03.3 |
| FR-10, FR-11 | RA-04 | C, E2E | AC-04.1, AC-04.2 + every API-01 error code (400/403/413/500/502/503) |
| FR-12 | RA-04, RA-02 | C, RC, E2E | AC-04.3, STORY-07 AC-2 |
| FR-13 | RA-05, RA-04 | U, C, API, E2E | AC-04.4, STORY-08 AC-2 |
| FR-14 *(conditional)* | RA-09 | U, API, RC, E2E | AC-05.1, AC-05.2 |
| FR-15 | RA-05, RA-03 | U, API, RC | Invalid address never reaches the auto-reply; relay re-check → `skipped` |
| SDD §7.3 Payload > 16 KB → `413 TOO_LARGE` before parsing | RA-01 | API, E2E | TD-02 |
| SDD §7.3 `hostname` must be in `ALLOWED_HOSTNAMES` | RA-01, RA-07 | API | Mocked siteverify (can't be produced on Preview with test keys) |
| SDD §7.3 Formula-injection escaping (`=`, `+`, `-`, `@` in `name`/`message`) | RA-02 | RC | TD-04 |
| SDD §7.3 Auto-reply rate limit (one per address per hour) | RA-03 | RC, E2E | TD-09. The owner is still notified |
| SDD §7.3 / API-02 Concurrency (`LockService`) | RA-02 | RC | Two parallel `curl` calls, both rows intact |

Detailed `TC-` cases will be in TEST-CASES-PORT-27 (next step: `/test-case-generator`).

## 6. Environments

| ID | Environment | Purpose | Prerequisites (keys, sandboxes, seed data) | Status / source |
|---|---|---|---|---|
| ENV-01 | Local dev (`npm run dev`, Node 22) | U, C, API runs. Local E2E for the real-key Turnstile path on `localhost` | Proposed test tooling installed (Q-01). `.env.local` with Cloudflare test keys and the test relay URL/secret. Real site key with `localhost` allowed for the AC-01.2 real-key check | Tooling **Open (Q-01)**. Env vars: SDD §9. No `.env.example` exists yet (codebase; STD-SEC-02 Proposed) |
| ENV-02 | Vercel Preview | E2E (live), story acceptance runs, fault injection by changing env vars (502 case) | Preview env vars: `NEXT_PUBLIC_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` (Cloudflare test keys, A-04), `CONTACT_RELAY_URL`/`CONTACT_RELAY_SECRET` (test relay), `ALLOWED_HOSTNAMES`. Ability to edit Preview env vars and redeploy | **Open (Q-03)**: hosting is unconfirmed (SDD Q-10, BACKLOG Q-13) and the Preview Turnstile approach is open (BACKLOG Q-08, decided by TASK-05.1) |
| ENV-03 | Apps Script **test** deployment + test `Submissions` Sheet | RC tests, back end for ENV-01/ENV-02 | Test Sheet with the §7.1 header row. Script Properties (`CONTACT_RELAY_SECRET`, `OWNER_EMAIL` = owner **test** inbox, `AUTO_REPLY_SENDER_NAME`, `RETENTION_MONTHS`). Deployed version recorded in `integrations/apps-script/README.md` | To be created in TASK-01.2 / TASK-01.4 (SDD §9). Owner-only steps. **Shares the owner's Gmail quota with production unless Q-19 says otherwise** |
| ENV-04 | Production (Vercel Production + production relay + production Sheet + real Turnstile keys) | Production smoke (one real submission), rollback check, post-release monitoring | Production env vars and relay set in TASK-11.1. Previous deployment kept for rollback. Web3Forms key still valid until TASK-11.2 | Created at W7 (BACKLOG A-13). No testing beyond PR/MON |
| ENV-05 | Test mailboxes | Owner test inbox (for `OWNER_EMAIL` on ENV-03). Two external "visitor" mailboxes: one Gmail and one non-Gmail (e.g. Outlook.com) | Dedicated accounts used only for testing, with plus-addressing for unique addresses per run (needed because of the 1 h auto-reply rate limit) | **Open (Q-04)**: BACKLOG TASK-03.3 needs them but doesn't say who provides them |
| ENV-06 | CI | Run lint, build and the automated U/C/API suites on every PR | GitHub Actions workflow (STD §16 item 3) | **Does not exist** (codebase; STD Q-07). **Proposed (Q-02)** |

**Third-party test keys:** Cloudflare publishes Turnstile test site keys and secret keys (always pass, always fail, force interactive challenge, token already spent). SDD §9 names them for local development, and BACKLOG TASK-05.6 uses them on Preview. They are public test values, so they are not secrets. There is no sandbox for Google Apps Script, Sheets or Gmail. ENV-03 *is* the sandbox.

## 7. Test Data

All test data is synthetic. No real visitor data is copied into tests, fixtures, screenshots or defect reports.

| ID | Data set | Used by | Source / generation | Privacy |
|---|---|---|---|---|
| TD-01 | Valid enquiries: name "Test Visitor <run-id>", message tagged `[PORT-27 TEST <run-id>]`, email either `visitor+<run-id>@example.com` (no delivery expected) or `<test-mailbox>+<run-id>@<provider>` (delivery tests) | E2E, RC, PR | Generated per run. `<run-id>` = date + sequence, so rows and emails can be found and deleted | Synthetic. Test mailboxes are team-owned test accounts (Q-04), not personal addresses. Don't send relay traffic to `@example.com` when emails will actually be sent (it bounces and uses quota) |
| TD-02 | Validation boundaries: name 0 / 1 / 100 / 101 chars and whitespace-only; email 254 / 255 chars and malformed set (`a@`, `@b.com`, `a b@c.com`, no TLD); message 0 / 1 / 5,000 / 5,001 chars; body just under and over 16 KB; malformed JSON | U, API, E2E | Generated strings | Synthetic |
| TD-03 *(conditional)* | Phone: blank, `+44 20 7946 0958` (Ofcom drama range), `+1 202-555-0123` (NANP fictional 555-01xx), `(020) 7946-0958`, `abc`, 5 chars, 31 chars | U, API, RC, E2E | Reserved fictional ranges | No real numbers |
| TD-04 | Hostile and unusual content: `=SUM(1)`, `+1+1`, `-2`, `@cmd` in `name`/`message`; `<script>alert(1)</script>` and HTML tags (must arrive as plain text in both emails); emoji, accented and RTL names; multi-line message; message > 500 chars (auto-reply truncation) | RC, E2E, M | Hand-written list | Synthetic |
| TD-05 | Bot-check tokens: Cloudflare always-pass, always-fail, force-interactive and already-spent test keys. Missing token. Token older than 300 s. Mocked siteverify responses (`success:false`, wrong `hostname`, non-200, network error) | API, C, E2E | Cloudflare published test keys (SDD §9). Mocks in API tests | Public test values |
| TD-06 | Honeypot payloads: `website` filled with a URL; with whitespace only | API, E2E | Direct `curl` requests to ENV-02 | Synthetic |
| TD-07 | Duplicates and retries: one fixed `submissionId` UUID sent twice within 10 min. Two different submissions sent in parallel | RC, E2E | `curl` scripts | Synthetic |
| TD-08 *(conditional)* | Retention: backdated rows at 23 and 25 months with `RETENTION_MONTHS = 24`, plus the header row | RC | Rows written into the **test** Sheet only | Synthetic |
| TD-09 | Rate limit: two accepted submissions from the same plus-address within 1 h | RC, E2E | TD-01 with a fixed address | Synthetic |
| TD-10 | Spam baseline and post-release counts | MON | Owner counts junk in the real inbox (pre-release) and Turnstile analytics / Sheet (post-release) | **Real data: record counts only.** No message content, names or addresses are copied into test reports |

**Clean-up:** test rows are deleted from the test Sheet at the end of each wave. The one production smoke row is deleted after XC-11. Test emails stay in test mailboxes only.

## 8. Entry and Exit Criteria

### 8.1 Entry criteria (testing can start)

- **EC-01** The owner has either approved BRD-PORT-27 and SDD-PORT-27, or explicitly accepted testing against the v0.1 drafts (Q-17). The ADR-01–ADR-04 decisions are recorded in the SDD (outputs of TASK-01.1 and TASK-05.1).
- **EC-02** This test plan is approved, including the tooling decision (Q-01) and the defect policy (Q-12).
- **EC-03** *(per story, for E2E)* The story's FE/BE tasks are merged, the build deploys to Vercel Preview, and `npm run lint` and `npm run build` pass.
- **EC-04** ENV-02 and ENV-03 are ready: env vars set, the test relay deployed and its version recorded in the README, the test Sheet has the §7.1 header row, and the Turnstile test keys are configured.
- **EC-05** ENV-05 test mailboxes exist and are reachable by the tester (Q-04).
- **EC-06** *(for U/C/API levels, if Q-01 is approved)* The test runner is installed and `npm test` runs locally (and in CI if Q-02 is approved).
- **EC-07** *(for W8 / AC-01.4)* Spam baseline counting started at least one week before the W7 release (Q-07).

### 8.2 Exit criteria per wave

| Wave | Exit criteria (from BACKLOG §4, plus test-specific ones) |
|---|---|
| W1 | Backlog: spikes recorded and ADR decisions made; `validateSubmission` merged; honeypot input, status region and labelled fields merged; the Web3Forms form still works. **Test:** U tests for COMP-03 pass for every TD-02 boundary (if Q-01 is approved); keyboard and screen-reader check that the honeypot is skipped and not announced (TASK-04.1 AC-2/AC-3) |
| W2 | Backlog: `POST /api/contact` on Preview returns 400/413/200 (relay stubbed); the form posts JSON to `/api/contact` with no Web3Forms request and no `access_key` literal; Sheets, widget and env vars exist. **Test:** API tests for 400 `BAD_REQUEST`, 400 `VALIDATION`, 413, 500 and the no-PII log line pass; `git grep` finds no `access_key` |
| W3 | Backlog: relay appends a row to the test Sheet; the route returns 403 for missing/invalid tokens and silently drops honeypot hits; the form shows the widget, sending state, styled error and inline field errors. **Test:** API tests for honeypot (no downstream calls), 403 and hostname mismatch pass; C tests for state transitions pass; RC: append order and formula injection (TD-04) pass |
| W4 | Backlog: test relay live and wired to Preview; one manual submission gives `ownerNotification=sent` and `autoReply=sent`; relay ignores calls without the secret; a repeated `submissionId` returns `duplicate:true`. **Test:** API tests for 503 fail-closed, 502 relay timeout and partial-success 200 pass; RC: secret, dedupe, concurrency and store-first ordering pass |
| W5 | Backlog: E2E for STORY-01, 02, 04, 05, 06, 07, 08 pass on Preview with results recorded; auto-reply guards merged; Q-04/Q-05 answered. **Test:** a11y pass (TASK-06.4) recorded; fault-injection checks for NFR-06 pass; no open Blocker defect in RA-01, RA-02 or RA-07 |
| W6 | Backlog: STORY-03 E2E passes (auto-reply in an external inbox, not spam); STORY-09/10 pass or are `Withdrawn`; owner signs off the Preview. **Test:** full regression pass on the final Preview build (all E2E story runs + automated suites); NFR-07 headers checked on both providers; NFR-08 measurement recorded (target per Q-05); one exploratory session done and its findings triaged; XC-01–XC-10 met |
| W7 | Backlog: production relay deployed and env vars set; one real production submission produces the row, owner email and auto-reply; rollback confirmed. **Test:** XC-11 and XC-13 met; the production smoke row deleted |
| W8 | Backlog: spam comparison against the baseline recorded (AC-01.4); Web3Forms key retired if Q-14 (BACKLOG) confirms. **Test:** AC-01.4 result recorded against the agreed target; Turnstile interactive-challenge share recorded for NFR-02 (Q-06) |

### 8.3 Release exit criteria (go / no-go at W7)

- **XC-01** Every AC of the Must stories passes on ENV-02 at the levels in §5: STORY-01, 02, 03, 04, 05 and 06. That is AC-01.1–AC-01.3, AC-02.1–AC-02.3, AC-03.1–AC-03.3, AC-04.1, AC-04.2, AC-04.5 and the derived ACs of those stories. AC-01.4 is excluded (post-release).
- **XC-02** Every AC of the Should stories (STORY-07, STORY-08, and STORY-10 unless `Withdrawn`) passes. A failure is acceptable only as a Minor defect accepted in writing by the owner.
- **XC-03** STORY-09 (Could) either passes or is `Withdrawn`/deferred by the owner. No half-delivered phone field ships.
- **XC-04** No open Blocker or Major defects. Open Minor defects are no more than the agreed limit (**TBD, Q-12**; recommended ≤ 5), each listed and accepted by the owner. No open defect of any severity in RA-01, RA-02 or RA-07 (abuse, data loss or secrets).
- **XC-05** Security checks pass (NFR-03):
  - `git grep` finds no secret value, relay URL or `access_key` literal;
  - the production client bundle contains only `NEXT_PUBLIC_TURNSTILE_SITE_KEY` (TASK-11.1 AC-2);
  - a relay call without the secret stores and sends nothing;
  - an API-01 call without a valid token returns 403.
- **XC-06** The abuse suite produces **zero** rows, owner emails and auto-replies in each case: honeypot, always-fail token, missing token, siteverify unavailable (503, API level) and hostname mismatch (API level).
- **XC-07** Accessibility checks pass (NFR-04, WCAG 2.1 AA unless Q-14 changes it):
  - keyboard-only completion including the force-interactive widget;
  - VoiceOver announces success, error, field errors and the verification prompt;
  - contrast ≥ 4.5:1 for status panels and field errors in both themes;
  - zero critical or serious violations on the Contact section if axe is adopted (Q-14).
- **XC-08** Reliability fault-injection checks pass (NFR-06):
  - relay unreachable → 502, data kept, no emails;
  - owner email failure → row with `ownerNotification=failed` and `error`;
  - partial success → visitor sees success;
  - store failure → no emails.
- **XC-09** The automated U/C/API suites are green on the release commit, in CI if Q-02 is approved, otherwise as a recorded local run. If Q-01 rejects automation, the equivalent scripted manual runs are recorded with evidence on each E2E issue.
- **XC-10** `npm run lint` is clean and `npm run build` succeeds (STD DoD). `npm audit --omit=dev` reports no high or critical issues (STD-SEC-06, Proposed).
- **XC-11** Production smoke (STORY-11 AC-1): one real submission produces the production row, the owner email and an auto-reply in the inbox (not spam) within 5 min (Q-09). Rollback is available and the previous deployment still submits (STORY-11 AC-2).
- **XC-12** NFR-08: the Turnstile script is not render-blocking. The Lighthouse comparison meets the Q-05 target once it is set. Until then the measurement is recorded and the owner accepts it.
- **XC-13** NFR-01: configuration review confirms every service is on a free plan with no paid add-on, and no new runtime npm dependency was added.

**After release (closure of PORT-27, not a release gate):** AC-01.4 spam reduction ≥ the target agreed in Q-07, measured ≥ 2 weeks after W7.

## 9. Defect Management

- **Severity** (aligned with the STD §15 review scale; Trivial = STD "Nit"):

  | Severity | Definition for PORT-27 | Examples |
  |---|---|---|
  | Blocker | A genuine enquiry is lost or not stored; a secret is exposed; spam or a direct call reaches storage or email; the auto-reply can be triggered without verification; the form can't be submitted at all | Honeypot false positive on Chrome autofill; relay works without the secret; stuck "Sending…" with no error |
  | Major | A Must AC fails but a workaround exists; an email is not sent and the failure is not visible in the Sheet; the form can't be completed with keyboard or screen reader; wrong error message hides the `mailto` fallback | Auto-reply lands in spam on Gmail; 502 shows the success panel |
  | Minor | A Should/Could AC is partly met; cosmetic or wording problems; contrast just below target in one theme | Field error text overlaps on mobile in dark mode |
  | Trivial | Typos or alignment with no effect on use | Extra space in the success text |
- **Priority:** P1 fix before the next wave exit; P2 fix before release; P3 fix after release or accept.
- **Workflow:**
  1. Log the defect.
  2. Triage it (severity, priority, story/AC) within one working day.
  3. Fix it on a `fix/` branch (STD-GIT-01, Proposed).
  4. Retest at the level where it was found, plus the matching automated test where tooling exists.
  5. Close it with evidence.
  6. A rejected or deferred defect needs the owner's note.
- **Where defects are logged:** **TBD (Q-13).** The recommendation is the same tracker as the backlog issues: GitHub Issues with the label `type:bug` (BACKLOG Q-09), linked to Jira PORT-27. Until this is decided, defects are logged as comments on the related backlog E2E task.
- **Bug report fields:**
  - ID and title;
  - environment (ENV-xx, deployment URL or commit, test relay version);
  - steps;
  - expected and actual results;
  - evidence (screenshot, Sheet row, email headers, log line). Evidence must contain no real PII;
  - severity and priority;
  - traces: STORY / AC / TC / RA.

## 10. Schedule

There is no release date (BACKLOG A-14, Q-10), so testing is scheduled per wave, not per calendar date. W8 starts ≥ 2 calendar weeks after W7.

| Wave | Testing activities |
|---|---|
| Before W1 | Answer the tooling and environment questions (Q-01–Q-04). Start the spam baseline count (Q-07). Generate TEST-CASES-PORT-27 |
| W1 | Set up the test runner if Q-01 is approved. **This set-up is not in the estimate or backlog: add an enabler and re-estimate.** U tests for COMP-03. Honeypot a11y checks (TASK-04.1) |
| W2 | API tests for route core (400/413/500, log line). Static check: no `access_key`, no Web3Forms request |
| W3 | API tests for honeypot, token and hostname. C tests for the form state machine and error mapping. RC: append and formula injection on the test Sheet |
| W4 | API tests for 503/502/partial success. RC: secret, dedupe, concurrency, owner email and auto-reply content, rate limit, re-check, owner-email fault injection |
| W5 | E2E story runs on Preview: STORY-01, 02, 04, 05, 06, 07, 08 (BACKLOG E2E tasks). Accessibility pass (TASK-06.4). STORY-09/10 tests if not withdrawn |
| W6 | STORY-03 E2E (deliverability on two providers). Remaining conditional story runs. **Full regression** on the final Preview build. NFR-08 measurement. Exploratory session. Release readiness review against XC-01–XC-10 → owner sign-off |
| W7 | Production smoke (XC-11), rollback check, NFR-01 review (XC-13). Go/no-go decision. Remove the smoke row |
| W8 | AC-01.4 measurement and NFR-02 challenge-share check. Close PORT-27 testing with a short test summary report |

**Regression rule:** any fix merged after the W6 regression re-runs the automated suites, plus the E2E runs for the affected story, plus the abuse suite (XC-06) if COMP-02 or COMP-04 changed.

## 11. Roles and Responsibilities

| Role | Who | Responsibilities |
|---|---|---|
| Product owner / approver | Kashaf B. | Approves this plan, answers §14, accepts known defects, gives the go/no-go, owns the spam baseline and post-release measurement |
| Developer | Kashaf B. (A-02) | Writes and maintains U/C/API tests (if Q-01 is approved), fixes defects, keeps the test relay deployed and versioned |
| Tester | Kashaf B. (A-02); **independent tester TBD (Q-11)** | Writes and runs the scripted E2E and relay-contract runs, records evidence, logs defects, runs the a11y and exploratory sessions |
| Environment owner | Kashaf B. | Cloudflare, Google (Apps Script, Sheets, test mailboxes) and Vercel set-up for ENV-02–ENV-05 (owner-only steps, EST R-06) |

With one person in every role, nobody independently checks the developer's own assumptions. See TRK-06.

## 12. Testing Risks and Mitigations

| ID | Risk (to testing itself) | Mitigation |
|---|---|---|
| TRK-01 | No test tooling exists and adopting it is undecided (Q-01). Its set-up work is not in the estimate or backlog. Without it, error paths like 503 and hostname mismatch can't be proven at all on Preview | Decide Q-01 before W1. If approved, add an enabler and re-estimate. If rejected, accept code review as evidence for the API-only cases and record that as a known gap |
| TRK-02 | Apps Script (COMP-04/06) can't be run by the repo's tooling, and its deployed version can drift from `Code.gs` in the repo (SDD R-02) | Relay-contract `curl` scripts kept in the repo (Q-01). Every test run records the deployed version from the README (EC-04) |
| TRK-03 | The test relay runs on the owner's Google account and **shares the ~100 recipients/day `MailApp` quota with production** (SDD ADR-04). Heavy testing can exhaust it and break production email on the same day. The 1 h per-address rate limit also turns repeat runs into `skipped` | Budget ≤ 40 accepted email-sending submissions per test day. Use unique plus-addresses (TD-01). Use the relay stub or API mocks where email isn't under test. Don't test on release day. Q-19: run the test relay under a separate Google account |
| TRK-04 | Preview uses Turnstile **test keys** (A-04), so the real managed challenge and the real hostname allow-list are first exercised in production | Real-key runs on `localhost` (allowed by SDD §9). Hostname logic proven at API level. The production smoke (XC-11) includes a real-key submission. Keep rollback ready |
| TRK-05 | Every input is a draft and every ADR is `Proposed`. A fallback to ADR-01 Option 4 removes COMP-02, so most API-level tests disappear | EC-01 gates testing on the ADR decision. Re-plan this document (v0.2) if any ADR changes. IDs are appended, not reused |
| TRK-06 | One person develops and tests (A-02), so blind spots carry over from code into tests | Write the scripted runs from the ACs before coding (TEST-CASES-PORT-27). Run `/code-review` (STD-GIT-05). Hold one exploratory or usability session with someone else if possible (Q-11) |
| TRK-07 | No spam baseline yet (BRD R-07), so AC-01.4 can't be judged | Start counting now (EC-07, Q-07). If no baseline exists by W7, record AC-01.4 as "not measurable" rather than inventing one |
| TRK-08 | The coding standards were written before the SDD and assume no backend and Web3Forms (STD A-03, STD-SEC-05 honeypot = Web3Forms `botcheck`, STD-TST-06 "mock Web3Forms"). Testers could follow the wrong rule | This plan follows the SDD where they conflict. Raise Q-16 to update STD to v0.2 with Route Handler and test rules |
| TRK-09 | Deliverability results vary by provider, reputation and time, so a single pass proves little | Two providers, header checks (SPF/DKIM/DMARC), repeated in the production smoke. Record results as samples, not guarantees |
| TRK-10 | Apps Script cold starts (~1–2 s) and the 15 s client timeout make timing-based E2E checks flaky | Warm up the relay with one request before a run. Use generous waits for emails (5 min). Force timeouts with DevTools throttling rather than relying on real latency |
| TRK-11 | Honeypot false positives are silent (200 + fake success), so a normal run won't notice them | Explicit autofill checks in three browsers and one password manager (STORY-04 AC-3). Abuse-suite assertions check that the honeypot rule doesn't fire on genuine runs |
| TRK-12 | Test data leaks into the production Sheet or the owner's real inbox | ENV-03 uses an owner **test** inbox for `OWNER_EMAIL`. TD-01 tagging. One production smoke only, deleted afterwards |
| TRK-13 | The auto-reply `failed` path (as opposed to `skipped`) has no designed way to be triggered on demand | Q-18: accept code review plus the owner-email fault injection as evidence, or add a test-only Script Property hook (a design change) |

## 13. Assumptions

| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|
| A-01 | The plan is written against the **v0.1 drafts** with each `Proposed` ADR's recommended option (ADR-01 Option 2, ADR-02/03/04 Option 1), as in SDD A-01 and BACKLOG A-01. The user was not asked whether to proceed on drafts (non-interactive run) | Re-plan RA-01/RA-02 and §3 if an ADR changes | Q-17 |
| A-02 | Kashaf B. is the only developer and tester (BACKLOG A-03, STD A-01) | Roles, schedule and TRK-06 change | Q-11 |
| A-03 | STORY-09 (phone) and STORY-10 (privacy/retention) are planned as conditional scope. Their tests are withdrawn if the stories are withdrawn | Smaller scope; fewer TD sets | BACKLOG Q-04, Q-05 |
| A-04 | Vercel Preview uses Cloudflare Turnstile test keys (BACKLOG A-07, EST Q-09 suggestion) | ENV-02 set-up and the AC-01.2 evidence change | Q-03 |
| A-05 | The recommended tooling split (Vitest + RTL for U/C/API, scripted manual live E2E, optional Playwright for mocked UI journeys) is used for planning. It is **not** adopted until Q-01 is answered | Without it, more scripted manual checks and weaker evidence for API-only error paths | Q-01 |
| A-06 | The accessibility gate is WCAG 2.1 AA (BRD NFR-04), not the 2.2 AA basics in the STD | Additional 2.2 criteria (e.g. focus not obscured, target size) | Q-14 |
| A-07 | The severity scale follows STD §15 (Blocker/Major/Minor, with Trivial = Nit) | Re-label defects | Q-12 |
| A-08 | Defects are logged as comments on backlog E2E tasks until a tracker is chosen | Defects are hard to report on | Q-13 |
| A-09 | Known-defect policy: zero Blocker/Major at release, a limited number of owner-accepted Minors, none in RA-01/RA-02/RA-07 | XC-04 changes | Q-12 |
| A-10 | Browser coverage for E2E: latest desktop Chrome, Safari and Firefox (BACKLOG TASK-04.4). Mobile widths in responsive mode plus one real iOS Safari run | Visitors on other browsers are untested | Q-15 |
| A-11 | Honeypot hits are silently dropped with a fake success, and "stored but an email failed" shows success (SDD A-07/A-08, BACKLOG A-09). Expected results are written that way | Expected results change for TASK-04.2/TASK-01.6 tests | BACKLOG Q-12 |
| A-12 | Auto-reply tests check key content (visitor name, "within 2 business days", ≤ 500-char copy, reply-to, sender name), not exact wording, which is still open (BRD Q-06) | Exact-copy checks added once the wording is final | BACKLOG Q-06 |
| A-13 | There is no release date, so the schedule is by wave only | Calendar mapping and a Must-only cut | Q-10 |
| A-14 | "Detectable failure" for NFR-06 means visible in the Sheet's outcome columns. No proactive alert is tested | An alert feature would need design and tests | Q-08 |
| A-15 | The production smoke uses an owner-controlled test identity, and the row is deleted afterwards | Test data in production records | — |

## 14. Open Questions

Asked as one batch. Recommendations are given for each. None was answered (non-interactive run), so the assumptions above apply meanwhile.

| ID | Question | Ask (role) | Recommendation | Blocks |
|---|---|---|---|---|
| Q-01 | **Tooling:** adopt test tooling for PORT-27, and which? (STD Q-06, BACKLOG Q-07, EST Q-08) | Kashaf B. | Vitest + React Testing Library (jsdom) for COMP-03 unit, COMP-01 component and COMP-02 route-handler API tests (STD-TST-01). Keep live E2E as scripted manual runs on Preview. Playwright with `page.route` mocks for UI journeys is optional (STD-TST-03). Dev tooling is exempt from the STD-DEP-03 justification. Add an enabler and re-estimate | §3.1 automation, EC-06, XC-09, W1 |
| Q-02 | **CI:** add a GitHub Actions workflow (lint, build, tests, `npm audit`)? (STD Q-07) | Kashaf B. | Yes, as in STD §16 item 3, on PRs and `main` | ENV-06, XC-09, XC-10 |
| Q-03 | **Environments:** confirm production hosting is Vercel (Hobby) from this repo with Preview deployments available, and that Preview uses Cloudflare test keys (BACKLOG Q-08/Q-13, SDD Q-10) | Kashaf B. | Vercel Hobby. Test keys on Preview, real keys on Production and `localhost` | ENV-02, all E2E |
| Q-04 | **Test mailboxes:** who provides the owner test inbox and two external visitor mailboxes (Gmail + non-Gmail)? Can `OWNER_EMAIL` on the test relay point at a test inbox instead of your real Gmail? | Kashaf B. | Create one dedicated test Gmail and one Outlook.com account. Use plus-addressing per run. Point the test relay's `OWNER_EMAIL` at the test Gmail | ENV-05, AC-02.x, NFR-07, STORY-02 |
| Q-05 | **NFR-08 performance target:** what counts as "noticeably slower"? | Kashaf B. | On a production-like build, the mobile Lighthouse Performance score drops by no more than 5 points and LCP rises by no more than 200 ms versus the pre-change baseline. The Turnstile script is never render-blocking | XC-12 |
| Q-06 | **NFR-02 / AC-01.2 "majority / typical case":** what share of genuine visitors may see an interactive challenge? | Kashaf B. | Post-release: interactive challenges on ≤ 10% of Turnstile solves, and no known genuine visitor blocked (BRD OBJ-02) | NFR-02 evidence, W8 |
| Q-07 | **AC-01.4 baseline and target** (BRD Q-01, BACKLOG Q-03): can you start counting weekly junk now, and what reduction is the target? | Kashaf B. | Count for at least one week before release. Target ≥ 90% fewer junk messages reaching you | AC-01.4, EC-07, W8 |
| Q-08 | **NFR-06:** are the Sheet's outcome columns enough to make a failed email "detectable", or do you want a proactive alert? (BACKLOG Q-11) | Kashaf B. / SDD author | Sheet columns for now, plus Apps Script failed-execution notifications. An alert would need an SDD change first | NFR-06 scope, A-14 |
| Q-09 | **AC-02.1 "within a few minutes":** confirm a pass threshold | Kashaf B. | ≤ 5 minutes from submit to inbox (BACKLOG TASK-03.3) | AC-02.1, XC-11 |
| Q-10 | **Release date / test window:** is there a target date for PORT-27? (BACKLOG Q-10) | Kashaf B. | Set one after W1. Keep at least one wave for W6 regression | §10 calendar |
| Q-11 | **Who tests:** only you, or can someone else run one exploratory/usability session (ideally including a screen-reader user)? | Kashaf B. | You run the scripted tests. One 60-minute session with a second person before W6 sign-off | TRK-06, §11 |
| Q-12 | **Known-defect policy:** how many open Minor defects may ship, and which severities need your written acceptance? | Kashaf B. | Zero Blocker/Major. ≤ 5 Minor, each accepted in writing. None at all in RA-01, RA-02 or RA-07 | XC-04 |
| Q-13 | **Defect tracker:** Jira (where PORT-27 lives) or GitHub Issues (if the backlog is created there)? | Kashaf B. | The same place as the backlog issues: GitHub Issues with `type:bug`, linked to PORT-27 | §9 |
| Q-14 | **Accessibility standard and tool:** WCAG 2.1 AA (BRD NFR-04) or 2.2 AA (STD §11)? May we use axe (browser extension, or `@axe-core/playwright` if Playwright is adopted)? | Kashaf B. | 2.1 AA as the release gate, plus the 2.2 basics the STD already lists. axe DevTools browser extension (no repo dependency) + VoiceOver | NFR-04, XC-07 |
| Q-15 | **Browsers/devices:** which browsers and devices must pass? | Kashaf B. | Latest desktop Chrome, Safari and Firefox, iOS Safari and Android Chrome at mobile width | A-10, E2E runs |
| Q-16 | **Standards conflict:** update STD-sample-portfolio for the new Route Handler design? STD A-03 says no backend; STD-SEC-05 and STD-TST-06 refer to Web3Forms | Kashaf B. | Issue STD v0.2: replace STD-SEC-05/STD-TST-06 with "tests never call real Turnstile production keys, the production relay or real inboxes; use test keys, mocks and ENV-03" | TRK-08 |
| Q-17 | **Drafts:** proceed to test-case generation while BRD/SDD/BACKLOG are v0.1 drafts with `Proposed` ADRs? | Kashaf B. | Yes, for test design. Gate execution on EC-01 (ADR decisions recorded) | EC-01, everything |
| Q-18 | **Fault injection for the auto-reply `failed` path:** accept code review as evidence, or add a test-only Script Property (e.g. force a `MailApp` failure on the test deployment only)? | Kashaf B. / SDD author | Code review + the owner-email fault injection now. Add a test hook only if a defect shows up in this area | TRK-13, NFR-06 |
| Q-19 | **MailApp quota isolation:** can the test Apps Script deployment run under a separate Google account, so testing doesn't use the production email quota? | Kashaf B. | Yes: deploy the test relay from the test Gmail account in Q-04 | TRK-03, ENV-03 |
| Q-20 | **Conditional scope:** include the phone field (STORY-09) and the privacy note/retention (STORY-10)? (BACKLOG Q-04/Q-05) | Kashaf B. | Include both, as the SDD assumes | RA-08, RA-09, TD-03, TD-08 |
