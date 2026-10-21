# Estimate: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | EST-PORT-27 |
| Project | my-portfolio (`sample-portfolio`, Next.js) |
| Version | 0.1 (Draft) |
| Status | Draft — for team refinement. Estimated against a **draft** SDD in which all four ADRs are `Proposed` (A-01) |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed by Kashaf B. |
| Traces to | SDD-PORT-27 v0.1 (Draft — pending review), BRD-PORT-27 v0.1 (Draft — pending stakeholder review) |

**Change log**

| Version | Date | Author | Change (and reason for any re-estimate) |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (draft) | Initial estimate from SDD-PORT-27 v0.1. Non-interactive run: no velocity, reference stories, deadline or team details were provided, so the forecast is TBD and the questions are left open (§11). |

**Approvals** (once approved, IDs are permanent)

| Name | Role | Decision | Date |
|---|---|---|---|
| Kashaf B. | Owner / Delivery lead | Pending | |

## 2. Summary

| Measure | Estimate | Confidence | Basis |
|---|---|---|---|
| Size | **52 points** most likely (range **44–68**). Must 41 (34–55), Should 9 (8–10), Could 2 (2–3) | Medium–Low: 8 of 21 items are Low confidence because they depend on `Proposed` ADRs | §5 |
| Forecast | **TBD — needs velocity (Q-01).** Formula and arithmetic ready in §6 | — | §6 |
| Deadline fit | **Unknown.** Neither the BRD nor the Jira story gives a date (Q-03) | — | §6 |
| Infrastructure cost | **USD 0/month, USD 0/year, USD 0 one-off.** Vercel Hobby and Cloudflare Turnstile Free are $0 per their pricing pages (retrieved 2026-10-19). Google Apps Script, Sheets and Gmail are $0 **by assumption** (A-06), since Google publishes no price for them | High for the free tiers, Medium for staying inside them (A-08, Q-06) | §7 |
| Delivery risk | **Medium** | — | §8 |

Top drivers of uncertainty:
1. **All four ADRs are `Proposed` on a draft SDD and BRD** (SDD Q-01). If the owner rejects the Vercel function (BRD Q-04), ADR-01 falls back to Option 4 (Apps Script only). That pushes WI-03–WI-05 to the top of their ranges (R-01).
2. **Google Apps Script relay** (COMP-04, API-02): the 302 redirect, cold start, `LockService` and `CacheService` dedupe are new to this repo and sit outside its runtime and tests. This covers WI-05, WI-06 and WI-07 (R-02). Spike WI-01 is there to reduce it.
3. **No estimation basis.** Velocity, sprint length, team availability, reference stories and deadline are all unknown (Q-01–Q-03), so the points use proposed anchors (A-02) and no time forecast is possible.

## 3. Estimation Basis

| Input | Value | Source |
|---|---|---|
| Story-point reference stories | **Proposed anchors, not calibrated:** 1 = a config-only or one-element change with no logic (e.g. add the honeypot input, set env vars). 3 = one validated server endpoint step with error mapping, manually tested (e.g. Turnstile `siteverify` call with fail-closed handling). 5 = a component-level change with several states and an external integration (e.g. the ContactForm submit rewrite with status machine, timeout and error mapping). 8 = not used; would be a multi-service flow with unknowns. | Proposed anchors (A-02); team to calibrate (Q-02) |
| Velocity | **TBD** | TBD (Q-01) |
| Sprint length, team | **TBD.** This is a personal portfolio, and Kashaf B. is the only named stakeholder, but who builds it and their availability are not stated | TBD (Q-01) |
| Deadline | **None stated.** Jira PORT-27 priority is High, with no due date | BRD Appendix A; TBD (Q-03) |
| Environments | Local dev (`.env.local`, Turnstile test keys, separate test Sheet + Apps Script deployment), Vercel Preview, Vercel Production | SDD §9 |
| Load assumptions | Low-traffic personal site. The design ceiling is about 50 accepted submissions a day (Gmail `MailApp` 100 recipients/day ÷ 2 emails each). No actual volume or spam baseline given | SDD ADR-04, §7.7; Google Apps Script quotas page (retrieved 2026-10-19); actual volume TBD (Q-06), spam baseline BRD Q-01 / SDD Q-11 |
| Pricing basis | Published free-plan pricing: Vercel pricing page and Cloudflare Turnstile plans page (retrieved 2026-10-19). Google consumer-account services: no published price, $0 assumed (A-06). Currency USD, prices exclude tax (none applies at $0) | See §7 |

## 4. Scope of the Estimate

- **Included:** all of SDD-PORT-27 v0.1: COMP-01–COMP-06, API-01–API-04, FLOW-01–FLOW-03, the §7.1 data model, the §7.3 rule enforcement, the §8 cross-cutting concerns, the §9 deployment, configuration and rollout steps 1–5, and the §10 file impacts. Conditional scope is included as the SDD assumes it, but flagged: the optional phone field (FR-14, SDD A-11 / Q-06) as WI-16 and the retention job (COMP-06, SDD A-10 / Q-05) as WI-08.
- **Excluded:**
  - Everything in BRD §5.2 / SDD §2.3 (paid backend, admin UI, CRM, other page sections, multi-language, `Footer.jsx` social links).
  - An automated test framework. The SDD defers it to the Testing phase (SDD R-07). See Q-08.
  - Labour cost, which is not in scope for this skill.
- **Design gaps found** (raised as questions, not estimated):
  - **Turnstile on Vercel Preview (Q-09).** SDD §9 step 1 allows only the production domain and `localhost` on the widget, but step 3 tests FLOW-01/02 on a Vercel Preview URL. A Preview hostname would fail the widget domain check and the `ALLOWED_HOSTNAMES` check in COMP-02 unless it is added, or unless Preview uses Cloudflare's test keys.
  - **Owner alerting for email failures (Q-10).** NFR-06 says a failure must be detectable by the owner. In the SDD, `MailApp` failures are caught and written to the row as `failed`. Apps Script's failed-execution notifications only fire on uncaught errors, so the owner learns of a failed auto-reply only by looking at the sheet. No proactive alert is designed.
  - **Automated tests (Q-08).** There is no test framework, and the SDD defers one. If the Definition of Done for PORT-27 needs automated tests (e.g. for the pure COMP-03 module), that work is missing from the design.

## 5. Work Breakdown and Story Points

Points are relative to the proposed anchors in §3 (A-02). Lint (`eslint`) and self-review are assumed to be inside each item (A-09). Priority comes from the BRD priority of the requirements each item delivers.

### Spike

| ID | Work item | Type | Delivers (COMP / API / FR) | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-01 | Spike (time-boxed): prove the API-02 round trip from a Vercel Preview function to an Apps Script web app (302 → `script.googleusercontent.com`, JSON body, shared secret, cold-start latency) and that a `MailApp` auto-reply from the owner's Gmail lands in an external inbox (not spam) | Spike | ADR-01, ADR-04 (Proposed), API-02, API-04, NFR-07 | Must | 2 (time-boxed) | — | — | Q-04 (approve ADR-01) | Reduces R-02. Firms up WI-05, WI-06 and WI-07. Throwaway code |

### COMP-03 Submission validation module

| ID | Work item | Type | Delivers | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-02 | `app/lib/contact/validation.js`: pure `validateSubmission(input) → {valid, errors}` for name (1–100), email (≤ 254, pragmatic pattern), message (1–5,000), with trimming. Shared by client and server | Feature | COMP-03, FR-13, FR-15, §7.1, §7.3 | Must | 2 | — | High | — | Phone rule is in WI-16 |

### COMP-02 Contact Route Handler (API-01)

| ID | Work item | Type | Delivers | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-03 | `app/api/contact/route.js` core: `POST` with `runtime='nodejs'`, 16 KB `content-length` guard (413), JSON parse (400 `BAD_REQUEST`), COMP-03 validation (400 `VALIDATION` + `fields`), honeypot silent drop (200), server `submittedAt`, error mapping (500 `INTERNAL`), one structured no-PII log line per request | Feature | COMP-02, API-01, FR-01, FR-03, FR-15, NFR-03, §8 Observability | Must | 3 | 2–5 | Low | WI-02 | ADR-01 `Proposed`. Under the Option 4 fallback this logic moves into Apps Script with weaker HTTP error reporting (R-01) |
| WI-04 | Turnstile `siteverify` (API-03): form-encoded call with `TURNSTILE_SECRET_KEY`, `remoteip`, `idempotency_key=submissionId`; require `success` and `hostname` in `ALLOWED_HOSTNAMES`; missing token or failure → 403 `BOT_CHECK_FAILED`; network or non-200 → 503 `VERIFY_UNAVAILABLE` (fail closed) | Integration | COMP-02, API-03, FR-04, AC-01.3, §7.3 | Must | 3 | 2–5 | Low | WI-03, WI-17 | ADR-02 `Proposed`. New technology for this repo (R-03) |
| WI-05 | Relay client (API-02): POST `{secret, submission}` to `CONTACT_RELAY_URL` with a 10 s `AbortController` timeout, follow the redirect, parse the JSON; anything other than `ok && stored` → 502 `UPSTREAM`; stored with a failed email → 200 (partial success, SDD A-08) | Integration | COMP-02, API-02, FR-03, NFR-06 | Must | 3 | 2–5 | Low | WI-01, WI-03, WI-06 | ADR-01 `Proposed`. Apps Script redirect behaviour (R-02) |

### COMP-04 Submission Relay and COMP-05 Submissions Sheet

| ID | Work item | Type | Delivers | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-06 | `integrations/apps-script/Code.gs` `doPost(e)`: secret check against Script Property (`UNAUTHORIZED`), `LockService` 10 s script lock, `CacheService` `submissionId` dedupe (10 min, returns `duplicate:true`), formula-injection escaping of `name`/`message`, `appendRow` in fixed column order, write outcome columns, JSON response (`STORE_FAILED`, `BAD_REQUEST`) | Feature / Data | COMP-04, COMP-05, API-02, FR-03, FR-08, FR-12, NFR-06, §7.1, §7.3 | Must | 5 | 3–8 | Low | WI-01 | ADR-01 and ADR-03 `Proposed`. Apps Script runtime is new to the repo and can't be tested by the repo's tooling (R-02, R-05) |
| WI-07 | Emails (API-04) via `MailApp`: owner notification (`replyTo` visitor, full message, phone if any) and auto-reply (sender name, `replyTo` owner, "within 2 business days", 500-char plain-text copy); server-side email re-check (`skipped`); per-recipient 1 h rate limit `ar:<email>`; send only after a successful append; record `sent`/`failed`/`skipped` and `error` | Integration | COMP-04, API-04, FR-05, FR-06, FR-07, FR-15, NFR-07, §7.3 | Must | 3 | 3–5 | Low | WI-06 | ADR-04 `Proposed`. Wording and copy length open (SDD Q-07 / BRD Q-06) |
| WI-08 | COMP-06 retention job: `purgeOldSubmissions` deletes rows older than `RETENTION_MONTHS` (Script Property, default 24); set up the monthly time-driven trigger | Feature / Data | COMP-06, NFR-05, BRD §11 | Should | 2 | 1–3 | Low | WI-06 | Conditional on SDD Q-05 (retention). Withdrawn if no retention is chosen |
| WI-09 | Sheet and relay setup: create the private `Submissions` Sheet with the header row; bind and paste `Code.gs`; set Script Properties (`CONTACT_RELAY_SECRET`, `OWNER_EMAIL`, `AUTO_REPLY_SENDER_NAME`, `RETENTION_MONTHS`); deploy the web app (Execute as: Me, Anyone); authorise scopes; enable failed-execution notifications; create the separate test Sheet and deployment for dev; write `integrations/apps-script/README.md` (setup steps, deployed version) | Infra | COMP-04, COMP-05, §9 rollout step 2, §10, SDD R-02 | Must | 2 | — | Medium | WI-06, WI-07 | Manual steps in the owner's Google account (R-06) |

### COMP-01 ContactForm (`app/components/Contact.jsx`)

| ID | Work item | Type | Delivers | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-10 | Submit rewrite: remove the Web3Forms call and the `access_key` literal; `useState` status machine (idle/invalid/sending/success/error); `submissionId` via `crypto.randomUUID()`, reused on retry; JSON POST to API-01; `try/catch` with a 15 s `AbortController` timeout; map error codes (400/403/413/502/503/500/network) to messages with a `mailto:` fallback; keep data on error, reset on success; button `disabled` + `aria-busy` + "Sending…" | Feature | COMP-01, API-01, FR-10, FR-11, FR-12, NFR-03, §7.2, AC-04.1–AC-04.3 | Must | 5 | — | Medium | WI-03 (contract only) | Contract is fixed in the SDD. Changes if ADR-01 falls back to Option 4 (R-01) |
| WI-11 | Field-level validation UX: `id`s, visually hidden `<label>`s, `noValidate`, COMP-03 errors inline, `aria-invalid`/`aria-describedby`, focus on the first invalid field, server `fields` errors shown the same way | Feature | COMP-01, COMP-03, FR-13, NFR-04, AC-04.4 | Should | 3 | — | High | WI-02, WI-10 | |
| WI-12 | Turnstile widget: `next/script` with `lazyOnload`; explicit `turnstile.render` into a container with `theme` from the unused `isDarkMode` prop; `callback`/`expired-callback`/`error-callback`; reset after every attempt (single-use, 300 s tokens); FLOW-03 "Please complete the verification above" when there is no token | Feature / Integration | COMP-01, ADR-02, FR-01, FR-02, NFR-02, NFR-08, NFR-09, FLOW-03 | Must | 5 | 3–8 | Low | WI-10, WI-17 | ADR-02 `Proposed`. New third-party script and lifecycle (R-03) |
| WI-13 | Honeypot `website` input: off-screen wrapper, `aria-hidden`, `tabIndex={-1}`, `autoComplete="off"` | Feature | COMP-01, FR-01, AC-01.1 | Must | 1 | — | High | — | Autofill false-positive risk SDD R-06 is tested in WI-19 |
| WI-14 | Status region: replace `<p>{result}</p>` with `role="status"` `aria-live="polite"`; green and red panels with light/dark variants on the existing tokens; colour plus text | Feature | COMP-01, FR-10, FR-11, NFR-04, NFR-09, AC-04.5 | Must | 2 | — | High | WI-10 | |
| WI-15 | Privacy note under the submit button (wording per SDD §7.6) | Feature | COMP-01, NFR-05 | Should | 1 | — | Medium | — | Wording depends on SDD Q-05 / BRD Q-07 |
| WI-16 | Optional phone field end to end: `type="tel"` input, `autoComplete="tel"`, grid change; COMP-03 phone rule `^\+?[0-9 ().-]{6,30}$`; included in the payload, Sheet `phone` column and owner notification | Feature | COMP-01, COMP-03, COMP-04, FR-14, AC-05.1, AC-05.2 | Could | 2 | 2–3 | Low | WI-02, WI-06, WI-07 | Conditional on SDD Q-06 / BRD Q-05. Withdrawn (−2) if split into another ticket |

### Configuration, cross-cutting, testing and release

| ID | Work item | Type | Delivers | Priority | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|---|
| WI-17 | Configuration and secrets: create the Turnstile widget (allowed hostnames); set Vercel env vars (`NEXT_PUBLIC_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY`, `CONTACT_RELAY_URL`, `CONTACT_RELAY_SECRET`, `ALLOWED_HOSTNAMES`) for Production and Preview; `.env.local` with Cloudflare test keys | Infra | §9, NFR-03, ADR-02, rollout step 1 | Must | 1 | — | High | — | Preview hostname handling open (Q-09) |
| WI-18 | Accessibility check: keyboard-only pass, screen-reader announcement of the status region and field errors, Turnstile widget operability, contrast of both panels in light and dark themes | Test | NFR-04, AC-04.5, §8 Accessibility | Should | 2 | — | Medium | WI-11, WI-12, WI-14 | |
| WI-19 | Manual end-to-end tests on Preview (no test framework, SDD R-07): FLOW-01 (row, owner email, auto-reply, `replyTo`); FLOW-02 (honeypot silent drop, missing/invalid token 403, direct relay call without secret); FLOW-03; 400/413/502/503 paths; network drop and timeout; retry dedupe; auto-reply rate limit; partial success (email failure recorded); formula-injection input; browser autofill vs honeypot; dark mode | Test | FLOW-01–FLOW-03, §7.3, API-01 errors, NFR-06, SDD R-06 | Must | 3 | — | Medium | WI-03–WI-17 | Depends on Q-09 (Preview hostname) |
| WI-20 | Production release: rollout steps 3–4 (Preview sign-off, merge, one real test submission checking the row, owner email and auto-reply); confirm rollback (keep the Web3Forms key until WI-21) | Release | §9 rollout, rollback | Must | 1 | — | High | WI-19 | |
| WI-21 | Post-release: compare spam against the pre-release baseline after two weeks (Turnstile analytics + sheet review), then retire the Web3Forms key (rollout step 5) | Release | §8 Observability, AC-01.4, OBJ-01, ADR-01 consequences | Should | 1 | — | Medium | WI-20 | Baseline and target undefined (BRD Q-01 / SDD Q-11). Retirement depends on SDD Q-02. Two-week wait is calendar time, not effort |

### Totals

| Priority | Points (most likely) | Range | Items |
|---|---|---|---|
| Must | 41 | 34–55 | WI-01–07, 09, 10, 12, 13, 14, 17, 19, 20 |
| Should | 9 | 8–10 | WI-08, 11, 15, 18, 21 |
| Could | 2 | 2–3 | WI-16 |
| **Total** | **52** | **44–68** | 21 items |

Range arithmetic: High and Medium items count at their point value for both ends. Low items count at their range ends: WI-03 2–5, WI-04 2–5, WI-05 2–5, WI-06 3–8, WI-07 3–5, WI-08 1–3, WI-12 3–8, WI-16 2–3. Low total = 52 − 8 = 44. High total = 52 + 16 = 68.

Spread drivers: WI-06 and WI-12 (+3 each at the top of their range), then WI-03, WI-04, WI-05 and WI-07 (+2 each). All of them depend on `Proposed` ADRs.

**Contingency (not yet applied):** no contingency has been agreed. A visible buffer of about 15% (≈ 8 points) is proposed because four ADRs are `Proposed`, the SDD and BRD are drafts, and Apps Script is outside the repo's tooling. It applies only if the owner accepts it (Q-07, A-11). It is not hidden inside any item.

## 6. Delivery Forecast

**Forecast TBD — needs velocity, sprint length and availability (Q-01).** The totals in points still stand.

The arithmetic is ready for when velocity `V_low–V_high` (points per sprint) is known:
- Best case: 44 ÷ V_high sprints
- Likely: 52 ÷ V_mid sprints
- Worst case: 68 ÷ V_low sprints
- Contingency: + 8 points (≈ 15%) if agreed (Q-07), i.e. worst case (68 + 8) ÷ V_low
- Must-only option, if a deadline forces it: 34 ÷ V_high to 55 ÷ V_low sprints

**Deadline fit: Unknown.** No due date in the BRD or Jira PORT-27 (Q-03).

**Calendar items outside the points** (they add elapsed time whatever the velocity):
- About one week of spam baseline counting before release (BRD Q-01).
- The two-week observation period before WI-21.
- The owner's turnaround on SDD Q-01–Q-10 and the manual account steps (R-06).

**Sequencing / critical path:**
1. Answer SDD Q-01 (approve ADR-01) and do spike WI-01.
2. Build WI-02 (validation) and WI-17 (config) in parallel with the relay work, WI-06 → WI-07 → WI-09.
3. Build the route handler, WI-03 → WI-04 → WI-05, against the deployed test relay.
4. Build the form, WI-10 → WI-11 / WI-12 / WI-13 / WI-14 / WI-15 / WI-16.
5. Test: WI-18 and WI-19.
6. Release: WI-20, then WI-21 two weeks later.

The relay (WI-06/07/09) and the widget (WI-12) are on the critical path.

## 7. Infrastructure Cost

Deployment model: Cloud, free tiers only (BRD NFR-01). Hosting is Vercel (region not specified; presumed existing host, SDD A-12). Bot checks use Cloudflare Turnstile. Relay, store and email use Google Apps Script, Sheets and Gmail on the owner's consumer Google account. Currency USD, excluding tax.

| ID | Resource | Purpose (COMP) | Env | Sizing / quantity | Unit price (source, date) | Monthly | One-off | Notes |
|---|---|---|---|---|---|---|---|---|
| INF-01 | Vercel Hobby plan (existing site hosting + COMP-02 function) | COMP-01, COMP-02 | Prod + Preview | 1 Route Handler. Load far below the included 1M function invocations/month, 4 h Fluid Active CPU/month, 100 GB Fast Data Transfer | $0/month — https://vercel.com/pricing (retrieved 2026-10-19) | $0 | — | Hobby is "for personal, non-commercial use" and **can't buy usage beyond the caps** (R-07, SDD R-04 / Q-10). Existing hosting, so no new cost |
| INF-02 | Cloudflare Turnstile, Free plan | ADR-02, COMP-01, COMP-02 | Prod + Preview + dev | 1 widget (limit 20 per account), up to 10 hostnames per widget | $0, unlimited challenges — https://developers.cloudflare.com/turnstile/plans/ (retrieved 2026-10-19) | $0 | — | The 10-hostname cap matters for Preview URLs (Q-09). Needs a free Cloudflare account |
| INF-03 | Google Apps Script web app + time-driven trigger | COMP-04, COMP-06 | Prod + test deployment | ≤ 1 execution per accepted submission + 1 monthly purge | **$0 assumed (A-06).** Google publishes no price. Quotas per https://developers.google.com/apps-script/guides/services/quotas (retrieved 2026-10-19): 20,000 URL fetch calls/day, 6 min/execution, 30 simultaneous executions, 90 min/day trigger runtime | $0 | — | Consumer-account quotas, not purchasable |
| INF-04 | Gmail sending via `MailApp` | COMP-04, API-04 | Prod | 2 emails per accepted submission | **$0 assumed (A-06).** Quota 100 recipients/day (same Google quotas page, retrieved 2026-10-19) | $0 | — | **Hard ceiling of about 50 accepted submissions/day.** Shared with any other Apps Script mail the owner sends (SDD ADR-04) |
| INF-05 | Google Sheets / Drive storage | COMP-05 | Prod + test Sheet | 9 columns × 1 row per submission | **$0 assumed (A-06).** Google accounts include up to 15 GB of shared storage — https://one.google.com/about/plans (retrieved 2026-10-19) | $0 | — | 10M-cell Sheet limit (SDD ADR-03). Illustrative upper bound: even at the 50/day ceiling for 24 months (≈ 36,500 rows ≈ 330k cells), it is far below the limit |
| INF-06 | Web3Forms (retired after WI-21) | — | Prod | Current plan unknown | TBD (Q-11) | TBD | — | Presumed free plan (A-12). No saving counted |

| Environment | Monthly | Annual | One-off |
|---|---|---|---|
| Production (INF-01–INF-05) | $0 | $0 | $0 |
| Non-prod: Preview, local dev, test Sheet / Apps Script deployment | $0 | $0 | $0 |
| **Total** | **$0** | **$0** | **$0** |

The $0 confidence is High for Vercel Hobby and Turnstile (cited) and Medium for the Google services (no published price, A-06).

**Cost drivers and sensitivity:**
- Cost doesn't rise with load on these tiers. Instead, **capacity hits hard ceilings**:
  - Gmail is the first limit, at about 50 accepted submissions a day. Beyond it, emails fail and are recorded `failed` (SDD R-01).
  - Vercel Hobby can't buy extra usage.
  - Turnstile has no cap.
- Staying at $0 depends on Turnstile blocking spam before COMP-04 (BRD R-05).
- Moving off a ceiling has a cost that isn't known here: a paid Vercel plan if commercial use rules out Hobby (Q-10), or a domain plus transactional email (SDD ADR-04 Option 2) if volume goes past about 50 a day (Q-06). Those prices are not estimated (TBD, Q-06 / Q-10).

**TBD items:** INF-06 current Web3Forms plan (Q-11). Any upgrade path if Q-06 or Q-10 is answered against the free tiers.

## 8. Delivery Risk Assessment

**Overall rating: Medium.** The work is small, on a familiar stack, and has no data migration. But every architecture decision is still `Proposed` on draft documents. The core path depends on an integration (Apps Script) that is new to the repo and outside its tooling. There is no velocity or deadline to test the forecast against, and no automated tests.

| ID | Risk | Source (ADR / Q / dependency) | Likelihood | Impact | Effect on estimate (points / sprints / cost) | Mitigation |
|---|---|---|---|---|---|---|
| R-01 | Owner rejects the Vercel function or changes the ADR-01 architecture. Fallback is Option 4 (client → Apps Script directly, with Turnstile verification inside Apps Script) | ADR-01 Proposed, SDD Q-01, BRD Q-04 | Med | High | WI-03–WI-05 move to the top of their ranges (+6 pts), and WI-10 error mapping changes. Possible re-estimate | Get SDD Q-01 answered before sprint planning. Spike WI-01 |
| R-02 | Apps Script behaviour (302 redirect, cold start of about 1–2 s, `LockService`/`CacheService`) costs more than planned | ADR-01, SDD R-02, SDD R-03 | Med | Med | WI-05/06/07 up to +7 pts (high ends of ranges) | Spike WI-01 first; test deployment in WI-09 |
| R-03 | Turnstile widget lifecycle (explicit render, reset, expiry, theme) and `siteverify` are new to the team | ADR-02 Proposed | Med | Med | WI-04 and WI-12 up to +5 pts | Use Cloudflare test keys from day one (WI-17) |
| R-04 | No velocity, sprint length, availability or deadline, so the forecast and deadline fit can't be assessed | Q-01, Q-03 | High | Med | Forecast TBD | Answer Q-01–Q-03. Re-issue the estimate as v0.2 |
| R-05 | No automated tests. Relay and route logic are verified only manually, so regressions may surface late | SDD R-07, Q-08 | Med | Med | If automated tests are required, extra unestimated work (raised as Q-08, not added) | Keep COMP-03 pure. Full manual matrix in WI-19 |
| R-06 | Owner-only manual steps (Cloudflare and Google accounts, Apps Script authorisation, Vercel env vars) and answers to SDD Q-01–Q-10 block progress | SDD §13 People | Med | Med | No points; adds elapsed time | Do WI-17 and WI-09 early. Batch the questions |
| R-07 | Vercel Hobby terms (non-commercial) may not fit a freelance portfolio | SDD R-04 / Q-10 | Low | Med | Cost: a paid plan, price TBD. Or ADR-01 Option 4 (R-01) | Owner confirms Q-10 |
| R-08 | Gmail 100-recipient/day ceiling is reached during a spam wave or growth | ADR-04, SDD R-01 | Low | Med | Not a cost on the free tier. An upgrade path (domain + transactional email) would need a new ADR and estimate | Turnstile before COMP-04. Outcome columns. Q-06 volume |
| R-09 | Conditional scope changes: phone field, retention job, auto-reply wording and copy | SDD Q-05, Q-06, Q-07 | Med | Low | WI-16 −2 if split. WI-08 −2 if no retention. WI-07 within range | Owner decisions before planning |
| R-10 | Draft BRD and SDD change after review (requirements or ADRs) | SDD A-01, BRD status | Med | Med | Re-estimate; IDs kept, changes logged | Approve the BRD and SDD together (SDD Q-01) |
| R-11 | Turnstile rejects Vercel Preview hostnames, so the WI-19 Preview testing in rollout step 3 fails | Design gap, Q-09 | Med | Low | Small rework in WI-17 / WI-19, within points | Decide Q-09 (test keys on Preview, or add the Preview domain) |

## 9. Coverage Matrix

| Design element | Work items | Notes |
|---|---|---|
| COMP-01 ContactForm | WI-10, WI-11, WI-12, WI-13, WI-14, WI-15, WI-16 | |
| COMP-02 Contact Route Handler | WI-03, WI-04, WI-05 | |
| COMP-03 Validation module | WI-02, WI-16 (phone rule) | |
| COMP-04 Submission Relay | WI-01, WI-06, WI-07, WI-09 | |
| COMP-05 Submissions Sheet | WI-06, WI-09 | Sort/filter/CSV come from the Sheets UI (FR-09); no build work |
| COMP-06 Retention job | WI-08 | Conditional (SDD Q-05) |
| API-01 Submit contact form | WI-03, WI-10, WI-19 | |
| API-02 Relay to Apps Script | WI-01, WI-05, WI-06 | |
| API-03 Turnstile siteverify | WI-04 | |
| API-04 Owner notification + auto-reply | WI-01, WI-07 | |
| FLOW-01 Genuine submission | WI-10, WI-19, WI-20 | |
| FLOW-02 Bot rejected | WI-03, WI-04, WI-19 | |
| FLOW-03 Suspicious genuine visitor | WI-12, WI-19 | |
| ADR-01 (Proposed) | WI-01, WI-03, WI-05, WI-06, WI-10 | R-01 |
| ADR-02 (Proposed) | WI-04, WI-12, WI-13, WI-17 | R-03 |
| ADR-03 (Proposed) | WI-06, WI-09 | |
| ADR-04 (Proposed) | WI-01, WI-07 | R-08 |
| §7.1 Data model (`Submission` row, header, no migrations) | WI-06, WI-09, WI-16 | No migrations in the design |
| §7.2 State management (form status) | WI-10 | |
| §7.3 Rule enforcement (honeypot, token, gating, validation, FR-15, dedupe, size, rate limit) | WI-02, WI-03, WI-04, WI-06, WI-07, WI-10, WI-13 | |
| §7.6 UI changes | WI-10–WI-16 | |
| §8 Security (secrets, formula injection, relay secret) | WI-04, WI-06, WI-10, WI-17 | |
| §8 Performance (lazy script) | WI-12 | |
| §8 Reliability (ordering, outcome columns, failure notifications) | WI-06, WI-07, WI-09 | Proactive alert gap: Q-10 |
| §8 Observability (structured logs, Turnstile analytics, spam comparison) | WI-03, WI-21 | |
| §8 Accessibility | WI-11, WI-14, WI-18 | |
| §8 Privacy (note, private Sheet, retention) | WI-08, WI-09, WI-15 | |
| §9 Env vars and Script Properties | WI-09, WI-17 | |
| §9 Rollout steps 1–5 and rollback | WI-17 (1), WI-09 (2), WI-19 (3), WI-20 (4), WI-21 (5) | |
| §10 `integrations/apps-script/README.md` | WI-09 | |
| Testing (cross-cutting) | WI-18, WI-19 | Automated tests not in the design: **Gap**, see Q-08 |

## 10. Assumptions

| ID | Assumption | Effect if wrong | Related question |
|---|---|---|---|
| A-01 | Estimated against **draft SDD-PORT-27 v0.1** and **draft BRD-PORT-27 v0.1**, with the recommended option of every `Proposed` ADR (ADR-01 Option 2, ADR-02 Option 1, ADR-03 Option 1, ADR-04 Option 1). The user was not asked whether to proceed on a draft (non-interactive run) | Changed ADRs mean a re-estimate (R-01, R-10) | Q-04 |
| A-02 | Story points use the proposed anchors in §3, not team reference stories | All points scale with calibration | Q-02 |
| A-03 | The optional phone field is in scope as a Could (SDD A-11) | −2 pts if split out | Q-05 |
| A-04 | The retention job is in scope with 24 months (SDD A-10) | −2 pts if not wanted | Q-05 |
| A-05 | Testing is manual (WI-18, WI-19); no test framework is added in PORT-27 (SDD R-07) | Extra unestimated work if automated tests are required | Q-08 |
| A-06 | Apps Script, Sheets and Gmail cost $0 on the owner's existing consumer Google account. Google publishes quotas but no price for these | Monthly cost changes if a Workspace plan is needed | Q-06 |
| A-07 | Hosting stays on Vercel Hobby at $0 (SDD A-12); this is existing hosting, not a new cost | Paid plan (price TBD) or ADR-01 Option 4 | Q-10 |
| A-08 | Peak volume stays below about 50 accepted submissions a day, so all free-tier quotas suffice | Gmail ceiling reached; needs a new ADR and estimate | Q-06 |
| A-09 | Lint and self-review are part of each item's Definition of Done and are inside its points | Small extra effort if review is a separate step | Q-02 |
| A-10 | The owner's manual account work (Cloudflare, Google, Vercel) is counted in WI-09 and WI-17 | Elapsed time beyond the points (R-06) | — |
| A-11 | No contingency is applied in the totals. About 15% (8 pts) is proposed but not agreed | Forecast too optimistic if contingency is needed | Q-07 |
| A-12 | Web3Forms is currently on a free plan, so retiring it saves nothing | A small saving would be missed | Q-11 |

## 11. Open Questions

| ID | Question | Ask (role) | Affects (WI / INF / forecast) | Suggested answer |
|---|---|---|---|---|
| Q-01 | What is the team's velocity (points per sprint, as a range), sprint length, and who will build this, with what availability? | Kashaf B. (owner / delivery lead) | Whole §6 forecast | Give a velocity range from recent sprints. For a solo side project, consider weekly "sprints" with a velocity from the last 2–3 weeks of work |
| Q-02 | Do you have reference stories for 1, 3 and 5 points, or do you accept the anchors in §3? Is review a separate step? | Kashaf B. / team | All points (A-02, A-09) | Accept the §3 anchors and refine in planning poker |
| Q-03 | Is there a target date for PORT-27 (Jira priority High, no due date)? | Kashaf B. | Deadline fit (§2, §6) | Set one. Must-only scope is 41 pts (34–55) |
| Q-04 | Approve ADR-01–ADR-04 (and BRD Q-04: a free Vercel function is OK), and approve the BRD and SDD drafts, before development starts (SDD Q-01–Q-03)? | Kashaf B. | WI-01, WI-03–WI-07, WI-10, WI-12. Overall range (R-01) | Approve the recommended options. Run WI-01 first |
| Q-05 | Include the phone field in PORT-27 (SDD Q-06), and keep the 24-month retention job (SDD Q-05)? | Kashaf B. | WI-16 (2 pts), WI-08 (2 pts), WI-15 wording | Include both |
| Q-06 | Expected peak enquiries per day, and do you have a custom email domain (SDD Q-04)? | Kashaf B. | INF-03/04 (free-tier ceiling of about 50/day), A-06, A-08, R-08 | Below 50/day; no domain needed |
| Q-07 | Agree a visible contingency buffer? | Kashaf B. | §5 Totals, §6 forecast | About 15% (8 pts) while the ADRs are `Proposed`. Reduce once WI-01 is done |
| Q-08 | Does PORT-27's Definition of Done require automated tests (e.g. unit tests for COMP-03, a route handler test)? The SDD defers a test framework to the Testing phase | Kashaf B. / Testing phase | Not estimated (design gap). WI-19 | Defer as the SDD proposes. If not, update the SDD and re-estimate |
| Q-09 | How should Turnstile work on Vercel Preview deployments: Cloudflare test keys in the Preview env, or add the Preview hostname to the widget and `ALLOWED_HOSTNAMES`? | Kashaf B. / SDD author | WI-17, WI-19, R-11 | Test keys on Preview, real keys on Production |
| Q-10 | Should the owner get a proactive alert when an owner notification or auto-reply fails (NFR-06), beyond the sheet's outcome columns? Also confirm that Vercel Hobby terms are OK for your use (SDD Q-10) | Kashaf B. / SDD author | Design gap: possible extra item. INF-01, R-07 | Sheet columns are enough for now. Confirm Hobby |
| Q-11 | Which Web3Forms plan are you on today, and does it cost anything? | Kashaf B. | INF-06 | Free plan |
