# Runbook: v1.1.0 Contact form: honeypot drop and duplicate prevention (PORT-27 STORY-04 + STORY-07)

| Field | Value |
|---|---|
| Runbook ID | RUNBOOK-v1.1.0 |
| Size | **Full (kept lean).** The site part is a Vercel deploy-on-merge with no schema or data migration, which on its own would be Lite. But the release depends on manual steps in other systems: deploying the Google Apps Script relay (COMP-04) by hand, setting its Script Properties, preparing the production Google Sheet (COMP-05) and setting server env vars in Vercel. The skill's sizing rule says that needs Full. No change-request section, because none was asked for. |
| Release | v1.1.0 · scope STORY-04 (honeypot-filled submissions are silently dropped: TASK-04.1–04.4) and STORY-07 (no accidental duplicates: TASK-07.1–07.3) · production release task TASK-11.1 (W7) · traces SDD-PORT-27 §9, §7.3, ADR-01/02; EST-PORT-27 INF-01–INF-05; BACKLOG-PORT-27 W7; TEST-PLAN-PORT-27 ENV-04, XC-05/XC-11; TEST-CASES-PORT-27 v0.1 |
| Target | Production (ENV-04): Vercel Production for `sample-portfolio` (`<production-domain>`, Q-02) plus the production Apps Script relay and the production `Submissions` Sheet · window **TBD (Q-03)**. Proposed: a low-traffic weekday slot, not on a day of heavy testing (MailApp quota, TEST-PLAN TRK-03) · expected duration about 2–2.5 h including smoke checks |
| Deploy owner / approver | Kashaf B. (owner, developer and tester: BACKLOG A-03, TEST-PLAN A-02). Assumed, A-01 |
| Status | Draft, pending review · Readiness: **not yet checked.** No RELEASE-READINESS-v1.1.0 exists. Run `/release-readiness-checker` first (CHK-01) |

> **Read first: scope blocker (Q-01).** STORY-04 and STORY-07 can't work alone. Both depend on STORY-01 (BACKLOG: "Depends on: STORY-01 (route and relay)"). The honeypot check lives in the new `/api/contact` route (TASK-04.2) and the new relay (TASK-04.3). Dedupe lives in the new form (TASK-07.1) and the relay (TASK-07.2). Neither exists today: the codebase still posts straight to Web3Forms from `app/components/Contact.jsx`, and there is no `app/api/contact/` or `integrations/apps-script/`. The backlog and test plan also plan **one** production release for all of PORT-27 (TASK-11.1, gated by XC-01: every Must story STORY-01–06 passes). This runbook therefore assumes (A-02) that v1.1.0 is the first production release of the new contact path: the release commit carries STORY-04 and STORY-07 plus their STORY-01 prerequisite, and the relay and env setup from SDD §9 go out with it. If production already runs the route and relay from an earlier release, follow the "already live" path in STEP-02 to STEP-05. **STEP-06 (merge to production) stays `Blocked (Q-01)`** until the owner confirms what the release commit contains. In particular, shipping without STORY-02 means the owner gets **no email** for new enquiries, which is a regression from today's Web3Forms emails.

## 1. Overview

**What's being released.** The contact form stops posting to Web3Forms. It posts to a Next.js Route Handler (`POST /api/contact`, COMP-02) on Vercel. The handler forwards accepted submissions to a Google Apps Script web app (COMP-04), which appends a row to a private Google Sheet (COMP-05) and sends mail through `MailApp`. v1.1.0 adds two guards to that path:
- **STORY-04:** a hidden `website` honeypot field. When it is filled, the route returns a silent `200 {ok:true}` and makes no downstream call. The relay also rejects any call without the shared secret `CONTACT_RELAY_SECRET` (`UNAUTHORIZED`).
- **STORY-07:** the submit button is disabled while sending and `submissionId` is reused on retry. The relay treats a repeated `submissionId` within 10 minutes as already processed (`duplicate:true`), under a script lock.

**How it's deployed.**
- **Site:** merge to the production branch, then Vercel auto-deploys. This is presumed from the README. There is no `vercel.json` and no CI workflow in the repo, so it needs confirming (Q-02).
- **Relay:** pasted into the Sheet-bound Apps Script project by hand and deployed as a web app (Execute as: Me, Who has access: Anyone). This follows SDD §9 and TASK-01.4.
- **Config:** Vercel env vars and Apps Script Script Properties, entered by hand. This release has no migrations, feature flags or new npm dependencies (SDD §10).

**Riskiest parts.**
1. **Scope and dependencies (Q-01).** See the note above.
2. **The relay is a public URL.** It must never run in production without the secret check (BACKLOG A-13). It is deployed by hand, so it can drift from `Code.gs` in the repo (SDD R-02).
3. **Silent honeypot false positives.** Browser autofill could fill `website`, and the genuine visitor would see "success" while the enquiry is dropped (SDD R-06, TEST-PLAN TRK-11). Nobody would notice.
4. **The rollback path depends on Web3Forms still working.** Today's `Contact.jsx` holds the placeholder literal `YOUR_ACCESS_KEY_HERE`, and how the real key reaches production is unconfirmed (SDD §4, BRD Q-08). CHK-05 proves the rollback target actually submits.
5. **Retry and Turnstile idempotency (only if STORY-05 is in the build).** A STORY-07 retry reuses `submissionId` as the siteverify `idempotency_key` but sends a new token. If Cloudflare rejects that, every retry fails with `403`. Preview uses test keys, so the first time real keys exercise this is in production (TEST-CASES Q-09, TEST-PLAN TRK-04).

## 2. Prerequisites and Access

| Item | Needed for | Status / source |
|---|---|---|
| Owner decision on the release scope: what the release commit contains and what is already in production | STEP-06 and the path chosen in STEP-02–05 | **Open (Q-01)** |
| Vercel project access (Owner/Member) for the production project; production branch name; production domain | STEP-05, STEP-06, RB-01 | **Open (Q-02).** Hosting presumed from README (SDD A-12, BACKLOG Q-13) |
| Google account that owns the production Sheet and Apps Script (Kashaf B.); able to authorise `SpreadsheetApp` and `MailApp` scopes | STEP-02–04, RB-03 | Assumed (SDD §13) |
| Cloudflare account with the production Turnstile widget (only if STORY-05 is in the build) | STEP-01 | ENB-01 (W2). Status unknown, verified in STEP-01 |
| GitHub write access to `kashafbagewadi/sample-portfolio` to merge the release PR | STEP-06 | Assumed (repo remote) |
| Secrets, by name only: `CONTACT_RELAY_SECRET` (new production value, different from the test one), `TURNSTILE_SECRET_KEY`. Public: `NEXT_PUBLIC_TURNSTILE_SITE_KEY`. Config: `CONTACT_RELAY_URL`, `ALLOWED_HOSTNAMES`. Script Properties: `CONTACT_RELAY_SECRET`, `OWNER_EMAIL`, `AUTO_REPLY_SENDER_NAME`, `RETENTION_MONTHS` | STEP-03, STEP-05 | Production values generated or held by the owner in a password manager. **Never pasted into the repo, the PR, this runbook or chat** (NFR-03). Generation method: Q-12 |
| Backup / restore of the production Sheet: Google Sheets version history (named version) | STEP-02 | Assumed adequate (A-05, Q-04). The Sheet is new or near-empty, and this release changes no existing rows |
| Rollback target: the current production Vercel deployment, recorded and proven to submit through Web3Forms. Web3Forms key still valid | RB-01 | **Unverified.** CHK-04, CHK-05, Q-06 |
| Owner-controlled smoke-test mailbox (not `@example.com`; plus-addressing) for the one real production submission | SMK-07 | Open (TEST-PLAN Q-04, Q-13 here) |
| HTTP client (`curl`) for the honeypot and relay smoke checks | SMK-01–03, SMK-05 | Available on the owner's machine (assumed) |

## 3. Pre-Deploy Checks

- [ ] **CHK-01** Readiness verdict is **Go** or **Go with conditions** in `RELEASE-READINESS-v1.1.0`. None exists yet: run `/release-readiness-checker`. The test plan's go/no-go criteria are XC-01–XC-13. The STORY-04/07 cases are in TEST-CASES-PORT-27, and XC-01 also needs the Must stories STORY-01–06 (Q-01).
- [ ] **CHK-02** Scope confirmed in writing by the owner (Q-01): the release commit SHA `<release-sha>`, and which stories it contains. STORY-01 must be in it, or already in production. Whether shipping without STORY-02/03/05 is accepted must be recorded.
- [ ] **CHK-03** The release commit builds and lints. `npm run lint` is clean and `npm run build` succeeds on `<release-sha>` (XC-10). The Vercel Preview deployment of the release PR shows **Ready**. There is no CI (TEST-PLAN ENV-06), so record the local run.
- [ ] **CHK-04** Rollback target recorded: the current production deployment's ID/URL from Vercel → Project → Deployments (filter: Production), noted here as `<previous-prod-deployment>`.
- [ ] **CHK-05** The rollback target really works (STORY-11 AC-2, XC-11): one Web3Forms submission on the immutable URL of `<previous-prod-deployment>` reaches the owner. **If it doesn't** (e.g. production ships the `YOUR_ACCESS_KEY_HERE` placeholder), there is no working rollback form. Record that, and the owner decides go/no-go knowingly (Q-06).
- [ ] **CHK-06** Story evidence on Preview with the test relay (ENV-02/ENV-03). The P1 cases have passed and their results are recorded:
  - honeypot: TC-001, TC-002, TC-004, TC-005, TC-011;
  - visibility and keyboard: TC-012, TC-013;
  - autofill in three browsers: TC-016, TC-017, TC-018;
  - relay secret: TC-019, TC-020, TC-022.

  The STORY-07 E2E cases TC-033 and TC-036 also pass, and the relay dedupe case TC-034 passes (P2, Should story, XC-02).
- [ ] **CHK-07** Secrets check on `<release-sha>` (XC-05, NFR-03). Run `git grep -n -E "access_key|YOUR_ACCESS_KEY|script\.google\.com/macros|CONTACT_RELAY_SECRET\s*=\s*['\"]"` (read-only). It must find no literal values. `Code.gs` reads the secret and owner email from Script Properties (TASK-01.4 AC-3).
- [ ] **CHK-08** `integrations/apps-script/Code.gs` at `<release-sha>` is the version that passed CHK-06 on the test deployment. Compare it with the version noted in `integrations/apps-script/README.md`. It contains the secret check (TASK-04.3) **before** any append, and the `submissionId` dedupe under `LockService` (TASK-07.2).
- [ ] **CHK-09** *(only if STORY-05 is in the build)* The TASK-05.1 spike outcome is recorded: Turnstile accepts a new token under a reused `idempotency_key`, or the route uses a per-attempt key (TEST-CASES Q-09). Otherwise STORY-07 retries can fail with `403` in production.
- [ ] **CHK-10** Release day isn't a heavy test day. The test relay shares the owner's ~100 recipients/day `MailApp` quota with production unless TEST-PLAN Q-19 moved it to another account (TRK-03, INF-04). Keep at least 20 recipients of headroom for the smoke checks and real visitors.
- [ ] **CHK-11** Spam baseline counting has started (TEST-PLAN EC-07, Q-07 there). This is **not** a gate. It is recorded so the W8 measurement (TASK-11.2) is possible.

## 4. Deployment Steps

Order:
1. Bot-check config.
2. Store.
3. Relay code and secrets.
4. Relay deployment, then checkpoint A.
5. Site env vars, then checkpoint B.
6. Merge.
7. Smoke checks.
8. Clean-up.

No migrations or feature flags exist in this release. Owner = Kashaf B. for every step (A-01).

| ID | Step (who) | Command / action (no secrets) | Verify | Rollback | Duration |
|---|---|---|---|---|---|
| STEP-01 | **Turnstile production widget and keys** *(only if STORY-05 is in the build; otherwise skip and note it)* (Owner) | Cloudflare dashboard → Turnstile → the PORT-27 widget (created in ENB-01). Confirm managed mode and that the allowed hostnames include `<production-domain>` (and `localhost`). Do not add Preview hostnames to the production widget unless TASK-05.1 decided so | Widget lists `<production-domain>`. Vercel → Settings → Environment Variables (Production) shows `NEXT_PUBLIC_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` and `ALLOWED_HOSTNAMES`, and the secret has no `NEXT_PUBLIC_` prefix (ENB-01 AC-2) | Remove the added hostname. Env var changes only take effect on the next deployment, so the current production is unaffected | 10 min |
| STEP-02 | **Production `Submissions` Sheet ready** (Owner) | *New path:* open the production Sheet created in TASK-01.2 (or create it) with a `Submissions` tab whose header row is exactly `submissionId, submittedAt, name, email, phone, message, ownerNotification, autoReply, error` (SDD §7.1). *Already-live path:* File → Version history → Name current version `pre-v1.1.0` | Header row matches §7.1 exactly. Share settings show only the owner's account (TASK-01.2 AC-1/AC-2). For the already-live path, the named version `pre-v1.1.0` exists | New path: delete the Sheet (nothing depends on it yet). Already-live path: restore the named version `pre-v1.1.0` | 10 min |
| STEP-03 | **Load the relay code and set Script Properties** (Owner) | In the production Sheet: Extensions → Apps Script. Replace the project's `Code.gs` with `integrations/apps-script/Code.gs` from `<release-sha>` (copy from the repo; no edits). Project Settings → Script Properties: set `CONTACT_RELAY_SECRET` (new production value from the password manager, **not** the test value), `OWNER_EMAIL`, `AUTO_REPLY_SENDER_NAME`, and `RETENTION_MONTHS` (unused unless STORY-10 ships; default 24, SDD §7.1). Run no functions by hand | The editor shows the release `Code.gs` (diff it against the repo file). All four properties are present by name. `Code.gs` contains no secret or email literal (TASK-01.4 AC-3) | New path: clear the project and delete the properties. Already-live path: saving code doesn't change the live deployment (it serves a fixed version). Revert the editor to the previous version's code if needed | 15 min |
| STEP-04 | **Deploy the production relay** (Owner) | *New path:* Deploy → New deployment → type Web app, description `v1.1.0 <release-sha-short>`, Execute as **Me**, Who has access **Anyone** → Deploy → authorise the `SpreadsheetApp`/`MailApp` (and `CacheService`/`LockService`) scopes when prompted → copy the `/exec` URL into the password manager as `CONTACT_RELAY_URL`. Turn on failed-execution email notifications (SDD §8 Reliability). *Already-live path:* Deploy → Manage deployments → edit the existing production deployment → Version: **New version** (`v1.1.0 <release-sha-short>`) → Deploy. The `/exec` URL is unchanged. Record the deployment ID and version number here: `<relay-deployment-id>` / `<relay-version>` | Manage deployments shows the deployment active at the new version. Then run **SMK-01 and SMK-02** (relay rejects a missing or wrong secret) and **SMK-03** (correct secret plus dedupe) at checkpoint A | New path: Manage deployments → **Archive** the deployment (the URL stops serving; the site doesn't call it yet). Already-live path: edit the deployment back to `<previous-relay-version>`. See RB-03 | 15 min |
| **Checkpoint A (go/no-go)** | Owner | Before any site change: SMK-01 and SMK-02 must pass (no row, no email). SMK-03 must show one row and `duplicate:true` on the repeat. **Any failure: archive the relay deployment (RB-03) and stop.** A public relay without a working secret check must not stay up (BACKLOG A-13) | — | — | 15 min |
| STEP-05 | **Vercel Production env vars for the relay** (Owner) | Vercel → Project → Settings → Environment Variables → Production scope: add or update `CONTACT_RELAY_URL` (the `/exec` URL from STEP-04) and `CONTACT_RELAY_SECRET` (same value as the Script Property). Neither gets a `NEXT_PUBLIC_` prefix. Don't trigger a redeploy of the current production. The vars are picked up by the STEP-06 deployment | The env var list (names only) shows both in Production, without a `NEXT_PUBLIC_` prefix. With STEP-01, all five SDD §9 names are present | Delete or restore the two vars. They are unused by the current production deployment, so there is no user impact | 10 min |
| **Checkpoint B (go/no-go)** | Owner | CHK-01 is Go, CHK-02 is answered (Q-01), CHK-05 is recorded, and checkpoint A passed. Write "GO v1.1.0 <time, TZ>" in the release record | — | — | 5 min |
| STEP-06 | **Merge the release to production. `Blocked (Q-01)`** (Owner). **Partly irreversible:** once live, real visitors' rows are stored and the owner notification and auto-reply emails can't be unsent. Safeguard: checkpoint B, plus the proven rollback target (CHK-05) | GitHub: merge the v1.1.0 release PR into the production branch (`main` presumed, Q-02) using the merge method the repo uses. Vercel builds and promotes a production deployment automatically (presumed, Q-02). Do not run `vercel --prod` or any other manual deploy | Vercel → Deployments: a new Production deployment for `<release-sha>` shows **Ready** and is assigned to `<production-domain>`. The build log has no errors. `https://<production-domain>/` loads in light and dark themes (TEST-PLAN §2.1 regression smoke). Then run SMK-04 onwards | **RB-01:** Vercel Instant Rollback to `<previous-prod-deployment>` | 10 min plus build time |
| STEP-07 | **Production smoke checks** (Owner) | Run SMK-04 to SMK-10 (§5) in order, using an owner-controlled mailbox for the one real submission | Every SMK passes, with evidence (screenshots, HTTP responses, row IDs) recorded in the release record | A failed P1 SMK is a rollback trigger (§6) | 45 min |
| STEP-08 | **Clean up smoke data and start hypercare** (Owner) | Delete the smoke rows (SMK-03 and SMK-07 `submissionId`s) from the production Sheet (A-15 of the test plan). Record the release (`<release-sha>`, `<relay-deployment-id>/<relay-version>`, time) and update `integrations/apps-script/README.md` with the deployed production version in a follow-up PR. **Do not** revoke the Web3Forms key: that is TASK-11.2 (W8), and it would remove the rollback path | No smoke rows remain. The release record is complete. Hypercare (§7) has started | Deleted rows can be restored from Sheet version history | 10 min |

## 5. Post-Deploy Verification

The smoke checks are production adaptations of the cited cases. Use owner-controlled addresses or `@example.com` addresses only where no email should be sent.

**Direct relay calls in production (SMK-01–03) depart from TEST-CASES A-08** ("direct relay calls only against the test deployment"). They are included because they are the only way to prove the production relay's secret check before the site depends on it. The owner needs to approve this (Q-07). If the owner says no, skip SMK-01–03 and rely on CHK-06/CHK-08 plus SMK-05.

| ID | Check | Traces (TC / AC) | Expected | Who |
|---|---|---|---|---|
| SMK-01 | `curl -sL -X POST "<relay-exec-url>" -H 'Content-Type: application/json' -d '{"submission":{"submissionId":"<new-uuid>","submittedAt":"<now-utc>","name":"Direct Delta","email":"direct.delta@example.com","message":"v1.1.0 smoke: no secret"}}'` (no `secret` property) | TC-019, STORY-04 AC-2, TASK-04.3 AC-1 | `{ok:false, code:"UNAUTHORIZED"}`. No new row. No email in the owner inbox or the Gmail Sent folder after 5 min | Owner |
| SMK-02 | As SMK-01 with `"secret":"wrong-secret-0000"` | TC-020, TASK-04.3 AC-2 | Same as SMK-01 | Owner |
| SMK-03 | As SMK-01 with the correct secret (read from the password manager into a shell variable, never typed into a file), an owner-controlled email, and one fixed `<new-uuid>`. Send it **twice** within 1 min | TC-022, TC-034, STORY-07 AC-2, TASK-07.2 AC-1 | First response `ok:true, stored:true`. Second `ok:true, stored:true, duplicate:true`. Exactly one row with that `submissionId`, in §7.1 column order. At most one owner email and one auto-reply, if the build has STORY-02/03 | Owner |
| SMK-04 | Release commit is live and the page renders | STORY-11 AC-1 (precondition), TEST-PLAN §2.1 regression | Production deployment = `<release-sha>`. The page and Contact section render in light and dark. No console errors from the form | Owner |
| SMK-05 | Honeypot silent drop in production: `curl -s -X POST "https://<production-domain>/api/contact" -H 'Content-Type: application/json' -d '{"submissionId":"<new-uuid>","name":"Bot Bravo","email":"bot.bravo@example.com","message":"v1.1.0 smoke honeypot","website":"https://cheap-widgets.example.com","turnstileToken":"x"}'` | TC-001, TC-004, AC-01.1 (honeypot part), AC-02.3 | `200 {"ok":true}`. No row, no owner email and no auto-reply after 5 min. The Vercel runtime log shows `outcome:"rejected:honeypot"` with no PII (TC-009) | Owner |
| SMK-06 | Honeypot invisible and unreachable by keyboard on production, at 375 px and 1280 px, in light and dark | TC-012, TC-013 | No `website` field visible. Tab order is name, email, message, (widget), submit. No horizontal scroll | Owner |
| SMK-07 | **One real submission with browser autofill** (Chrome) using the owner-controlled test identity. In DevTools, check the `website` value and the request payload | TC-016, TC-011, TC-005, STORY-04 AC-3, STORY-11 AC-1 | `website` is `""` after autofill. The payload has a UUID `submissionId` and `website:""`. The success panel shows. One production row appears. The owner email and the auto-reply (inbox, not spam, within 5 min) arrive if STORY-02/03 are in the build (XC-11) | Owner |
| SMK-08 | Double-click "Submit now" on a fresh fill (owner-controlled address with a new plus-tag) | TC-033, TC-024, TC-026, AC-04.3 | The Network tab shows exactly one POST to `/api/contact`. While sending, the button is disabled, has `aria-busy="true"` and reads "Sending…". There is exactly one row for that address | Owner |
| SMK-09 | Production client bundle has no server config. In DevTools → Sources/Search on production, search for `CONTACT_RELAY`, `script.google.com/macros`, `TURNSTILE_SECRET` and `api.web3forms.com` | TASK-11.1 AC-2, XC-05, TASK-01.7 AC-1 | No matches. Only `NEXT_PUBLIC_TURNSTILE_SITE_KEY` is present (if STORY-05 shipped). No Web3Forms request on submit | Owner |
| SMK-10 | Rollback still available | STORY-11 AC-2, TASK-11.1 AC-3 | Vercel shows Instant Rollback available to `<previous-prod-deployment>`. The Web3Forms key hasn't been revoked | Owner |

The Safari and Firefox autofill cases (TC-017, TC-018) are proven on Preview (CHK-06). They are not repeated in production unless SMK-07 shows a problem.

## 6. Rollback Plan

**Triggers.** The SDD and NFRs give no numeric thresholds, so these are proposed and **TBD (Q-05)**. Roll back on any of these:
- **A failed P1 smoke check:** SMK-01, SMK-02, SMK-03 (before the merge, only the relay is rolled back, RB-03), SMK-05, SMK-07 or SMK-09.
- **A genuine submission is silently dropped** by the honeypot. Evidence: an owner-controlled or known genuine enquiry with no row, or `rejected:honeypot` log lines that match a genuine attempt (TRK-11). This is a Blocker per TEST-PLAN §9.
- **Any visitor-facing `502 UPSTREAM` / `500 INTERNAL`** on more than `TBD (Q-05)` submissions in the first hour. Proposed: two consecutive genuine failures.
- **Duplicate rows or emails** for one `submissionId` (STORY-07 failure). Proposed: roll back the relay only (RB-03) if the site is otherwise healthy.
- **A server secret or the relay URL** appears in the client bundle (SMK-09). Roll back, then **rotate** `CONTACT_RELAY_SECRET`.
- *(If STORY-05 is in the build)* genuine retries get `403 BOT_CHECK_FAILED` (CHK-09 risk).

**Decision owner:** Kashaf B. (A-01). There is no second approver.

**Steps (reverse order of deployment):**
- **RB-01: Site.** Vercel → Deployments → `<previous-prod-deployment>` → Instant Rollback (or Promote to Production).
  - **Verify:** `<production-domain>` serves the previous build, and one Web3Forms submission reaches the owner (as CHK-05).
  - **Caution:** on the Hobby plan, Instant Rollback may only target the immediately preceding production deployment (confirm, Q-05). Don't ship another production deploy during hypercare without re-recording the rollback target.
  - About 5 min.
- **RB-02: Site env vars.** Leave `CONTACT_RELAY_URL` and `CONTACT_RELAY_SECRET` in place, because the previous build ignores them. Remove them only if the release is abandoned. If SMK-09 found a leak, rotate the secret: set a new value in both the Script Property and Vercel.
- **RB-03: Relay.**
  - *New path:* Manage deployments → Archive the production deployment. The `/exec` URL stops accepting calls.
  - *Already-live path:* edit the deployment back to `<previous-relay-version>`.
  - **Verify:** SMK-01 returns an error page or the previous behaviour.
  - Only archive if the site has already been rolled back (RB-01), otherwise the live form gets `502`.
- **RB-04: Store.** Keep the Sheet. Rows stored between STEP-06 and RB-01 are real enquiries. Do not delete them.
- **Communicate** (§8) and log the incident for Maintenance.

**Data:**
- Rows stored during the live window stay in the Sheet. After a rollback, new enquiries go to Web3Forms email only, so the Sheet and inbox are two sources for that period. Reconcile them by hand.
- Owner notifications and auto-replies already sent **can't be recalled**.
- Honeypot-dropped submissions were never stored, so they **can't be recovered** (this is why the silent-drop trigger matters).
- Revoking the Web3Forms key (TASK-11.2) is the one action that makes RB-01 useless. It is out of scope here and must wait for W8.

## 7. Monitoring and Hypercare

Proposed hypercare: **7 days, checked daily by the owner**, plus one check about 1 hour after STEP-06 (duration TBD, Q-10). The two-week spam measurement (AC-01.4, TASK-11.2) is separate and starts at STEP-06.

| What | Where | Look for | Frequency |
|---|---|---|---|
| Route outcomes | Vercel → Project → Logs (runtime), `event:"contact_submit"` | Counts of `accepted`, `rejected:honeypot`, `upstream_error` and `invalid`. Any `upstream_error` burst. `rejected:honeypot` lines at times a genuine visitor submitted. Vercel Hobby keeps logs only briefly (SDD §8), so check daily | 1 h after the release, then daily |
| Relay health | Apps Script → Executions. Failed-execution notification emails | Failed or timed-out executions. Lock timeouts (TC-042 path) | Daily |
| Store and outcome columns | Production `Submissions` Sheet | More than one row per `submissionId` (STORY-07). `ownerNotification`/`autoReply` = `failed`, and the `error` column (NFR-06; no proactive alert is designed, BACKLOG Q-11) | Daily |
| Missed enquiries | Owner inbox vs Sheet | Enquiries people say they sent that aren't in the Sheet (possible honeypot false positive) | Daily |
| Email quota | Apps Script / Gmail | Close to ~100 recipients/day (INF-04, about 50 accepted submissions) | Daily during spam waves |
| Bot check *(if STORY-05 shipped)* | Cloudflare → Turnstile analytics | Challenge pass/fail rate. Interactive-challenge share (NFR-02) | Daily |

## 8. Communication

This is a single-owner portfolio, so there is no team or customer list in any input (Q-08). Proposed:

| When | Who to notify | Channel | Message |
|---|---|---|---|
| Before STEP-01 | Owner's own release record (and any reviewer named in Q-08) | Release record / PR comment on the v1.1.0 PR | "Starting v1.1.0 production release. Rollback target `<previous-prod-deployment>`." |
| After STEP-07 | Same | Same | "v1.1.0 live at `<time, TZ>`; SMK-01–10 results; hypercare until `<date>`." |
| On rollback | Same, plus anyone who reported the problem | Same, plus a reply to that person | "v1.1.0 rolled back at `<time>`; reason; enquiries go to email via the previous form." |
| End of hypercare | Same | PR / Jira PORT-27 | Hypercare summary; reminder of TASK-11.2 at +2 weeks |

## 9. Assumptions and Open Questions

| ID | Assumption / question | Affects | Recommendation |
|---|---|---|---|
| A-01 | Kashaf B. is the deploy owner, approver and the only person with Vercel, Google and Cloudflare access (BACKLOG A-03, TEST-PLAN A-02) | All steps, §6 decision owner | Confirm in Q-02 |
| A-02 | v1.1.0 is the first production release of the new contact path. The release commit holds STORY-04 and STORY-07 **plus** their STORY-01 prerequisite, and the SDD §9 setup goes out with it. An "already live" path is given where it differs | STEP-02–06 | Confirm in Q-01 |
| A-03 | Production is Vercel Hobby, auto-deploying the production branch (`main`, the only branch in the repo) on merge, with Instant Rollback available (README, SDD A-12) | STEP-05, STEP-06, RB-01 | Confirm in Q-02 |
| A-04 | There are no schema or data migrations. The Sheet is a new store, and its column order is enforced by the relay (SDD §7.1) | Sizing, STEP-02 | — |
| A-05 | Google Sheets version history (a named version) is an adequate backup for this release | STEP-02, RB-04 | Confirm in Q-04 |
| A-06 | No change request is needed, because none was asked for | Template §10 omitted | Confirm in Q-09 |
| A-07 | Hypercare is 7 days of daily checks, and the rollback triggers in §6 are proposals | §6, §7 | Confirm in Q-05, Q-10 |
| Q-01 | **Blocking.** What exactly is in the v1.1.0 release commit, and what is already in production? STORY-04/07 need STORY-01 (route and relay). Is shipping without STORY-02 (owner email), STORY-03 (auto-reply) and STORY-05 (Turnstile) acceptable? Without STORY-02 the owner gets no email for new enquiries. Without STORY-05, only the honeypot guards the endpoint. The backlog and test plan plan a single release gated on STORY-01–06 (TASK-11.1, XC-01) | **STEP-06 `Blocked (Q-01)`**, STEP-01, CHK-02 | Release v1.1.0 together with STORY-01, 02, 03, 05 and 06, as the backlog plans. Or, at minimum, include STORY-01 and STORY-02 so the owner still gets emailed |
| Q-02 | Confirm the hosting: Vercel project name and plan, production branch, auto-deploy on merge, the production domain (for `ALLOWED_HOSTNAMES` and Turnstile), and who has access | STEP-01, 05, 06, RB-01 | Vercel Hobby, `main`, auto-deploy, owner-only access |
| Q-03 | Deployment window and time zone? | Target, §8 | A low-traffic weekday slot, not on a heavy test day |
| Q-04 | Is Sheet version history acceptable as the backup, or do you want a full copy (File → Make a copy) before STEP-03 on the already-live path? | STEP-02, RB-04 | Version history is enough. Take a copy only on the already-live path |
| Q-05 | Rollback triggers and thresholds (how many `502`s, over what period), and confirmation of the Vercel Hobby Instant Rollback limits | §6, RB-01 | Accept the §6 proposals. Check the rollback option in Vercel at CHK-04 |
| Q-06 | Does the current production form actually deliver through Web3Forms? Source has `YOUR_ACCESS_KEY_HERE`. How is the real key supplied (BRD Q-08)? | CHK-05, RB-01 | Prove it in CHK-05. If it doesn't work, record that rollback restores a non-working form and decide go/no-go knowingly |
| Q-07 | Allow direct calls to the **production** relay for SMK-01–03 (TEST-CASES A-08 restricts them to the test deployment)? | SMK-01–03, checkpoint A | Yes, with owner-controlled or `@example.com` data, deleted afterwards |
| Q-08 | Who, if anyone, should be told about the release or a rollback? | §8 | Owner-only release record, plus any reviewer |
| Q-09 | Is a change request needed for your organisation? | Template §10 | No, for a personal portfolio |
| Q-10 | How long should hypercare last? | §7 | 7 days |
| Q-11 | Should the release be tagged `v1.1.0` in Git, and should `package.json` `version` (currently `0.1.0`) be bumped? No input defines a versioning rule | STEP-08 | Tag `v1.1.0` on `<release-sha>` after SMK passes. Bump the version in the release PR |
| Q-12 | How is the production `CONTACT_RELAY_SECRET` generated and stored (length, password manager)? Is it distinct from the test secret? | STEP-03, STEP-05 | A long random value from a password manager, distinct from the test value, stored only in the Script Properties and the Vercel Production env var |
| Q-13 | Which owner-controlled mailbox is used for the production smoke submission (TEST-PLAN Q-04)? | SMK-03, SMK-07, SMK-08 | A dedicated test Gmail with plus-addressing |
| Q-14 | *(If STORY-05 is in the build)* Has TASK-05.1 confirmed that a reused `idempotency_key` with a new token is accepted by siteverify (TEST-CASES Q-09)? | CHK-09, STORY-07 retries | Confirm before release, or switch to a per-attempt key |
