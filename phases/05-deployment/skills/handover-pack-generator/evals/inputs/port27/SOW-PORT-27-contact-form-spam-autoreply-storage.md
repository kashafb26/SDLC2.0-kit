# Statement of Work: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)


## 1. Document Control

| Field | Value |
|---|---|
| Document ID | SOW-PORT-27 |
| Mode | **SoW** |
| Client | Kashaf B., portfolio owner (`my-portfolio`). Legal or trading name for signature: TBD (Q-02) |
| Delivery organisation | Delivery agency. Name TBD (Q-03) |
| Engagement | PORT-27: Contact form improvements for the personal portfolio site |
| Version / Status | 1.0 · **Approved** by the client sponsor (portfolio owner) and the delivery lead on 2026-10-01 (email). **Option B selected** (§6.2). |
| Date | 2026-10-01 |
| Traces to | BRD-PORT-27 v0.1 (Draft, pending stakeholder review) · SDD-PORT-27 v0.1 (Draft, pending review; ADR-01 to ADR-04 `Proposed`) · EST-PORT-27 v0.1 (Draft, for team refinement) · BACKLOG-PORT-27 v0.1 (Draft, for team refinement). No Discovery Brief was provided; the source requirement is Jira PORT-27 (BRD Appendix A) |
| Governing agreement | MSA or contract: TBD (Q-04) |
| Commercials | Per a separate commercial proposal, ref TBD (Q-05). Not in this document |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-09-24 | Delivery lead | First scoping draft from BRD, SDD, EST and BACKLOG PORT-27 v0.1. This was a non-interactive run, so the questions are recorded in §16 and the assumptions in §11 |
| 1.0 | 2026-10-01 | Delivery lead | Approved by the client sponsor and the delivery lead (email, 2026-10-01). Option B selected (§6.2). Delivery team: owner-built with agency support; velocity still TBD (Q-06) |

**Approvals / signatures**

| Party | Name | Role | Decision | Date |
|---|---|---|---|---|
| Client | Kashaf B. | Portfolio owner, approver | Approved (email) | 2026-10-01 |
| Delivery | Delivery lead | Delivery lead / account owner | Approved (email) | 2026-10-01 |

## 2. Background

Kashaf B. runs a single-page personal portfolio site built with Next.js 15 (App Router), React 19 and Tailwind 4, presumed to be hosted on Vercel. Its contact form (`app/components/Contact.jsx`) posts straight from the browser to Web3Forms, which forwards each message to the owner's inbox. Since the site went live the form has received a lot of junk messages. The form has no spam protection, sends visitors no acknowledgement, and keeps no record outside the inbox. Its feedback can stick on "Sending...." when the network fails, and nothing prevents double submits (BRD §3.1).

Jira story PORT-27 (priority High) asks for four things: spam protection that doesn't annoy real people, an automatic thank-you reply promising a response within 2 business days, a permanent record of submissions, and proper success and error messages. The owner asked for the solution to stay free, with no paid backend. A recruiter suggested an optional phone field (BRD Appendix A). This engagement delivers those improvements to the client's existing site.

## 3. Objectives and Success Measures

| Objective | Measure (MET- / BR-) | Target | Source |
|---|---|---|---|
| Stop junk submissions reaching the owner | OBJ-01 / BR-01: spam reaching the inbox per week, compared with the pre-release baseline (AC-01.4) | **TBD (Q-09).** The BRD proposes at least a 90% reduction; no baseline exists yet | BRD §4, Q-01 |
| Don't deter genuine enquirers | OBJ-02 / BR-01, NFR-02: genuine visitors blocked or shown a visible puzzle | Proposed: no known false positives; no visible puzzle for most visitors (to confirm, Q-12) | BRD §4, Q-02 |
| Set a response expectation for every enquirer | OBJ-03 / BR-02: share of valid submissions that get an auto-reply | 100% of non-spam submissions | BRD §4 (source AC "Auto reply works") |
| Keep a durable record of enquiries | OBJ-04 / BR-03: share of valid submissions retrievable outside the inbox | 100% | BRD §4 |
| Give visitors clear feedback | BR-04: AC-04.1 to AC-04.5 pass | All pass | BRD §7, §9 |
| Keep running cost at zero | OBJ-05 / BR-05, NFR-01: monthly cost of the contact-form tooling | £/$0 (free tiers only) | BRD §4 (owner comment) |

## 4. Constraints

- **Zero running cost, no paid backend.** "Would be nice to keep it free - I don't want to pay for a backend" (Kashaf B., Jira PORT-27 comment; BRD BR-05, NFR-01). Free-tier limits apply. The binding one is the Gmail `MailApp` quota of about 100 recipients a day, which is about 50 accepted submissions a day (SDD ADR-04, EST INF-04).
- **No paid SaaS plan.** If the Web3Forms autoresponder or storage are paid-only features, Web3Forms can't provide them (BRD R-01, SDD ADR-01).
- **Existing stack:** Next.js 15.5, React 19, Tailwind 4 and `motion`. There is no server code today, no test framework, and no new npm dependencies in the proposed design (SDD §4, §13).
- **Hosting:** presumed Vercel Hobby, which is "for personal, non-commercial use" (EST INF-01, SDD R-04). Whether that suits a freelance portfolio is still to be confirmed (Q-17).
- **Deadline:** none stated. The Jira priority is High with no due date (EST §3, Q-07).
- **Budget envelope for the engagement:** not given in the inputs. Commercial terms are in the separate commercial proposal (Q-05).
- **Calendar time outside the build effort:** about one week of spam-baseline counting before release, and a two-week observation period after release (EST §6, BACKLOG W8).

## 5. Approach (summary)

Delivery follows the 8-wave plan in BACKLOG-PORT-27 §4. Each wave has exit criteria. Stories are verified by scripted manual end-to-end runs on Vercel Preview, with the results recorded on each issue (BACKLOG §3 Definition of Done, A-05).

1. **De-risk (W1):** two time-boxed spikes, the Vercel to Apps Script relay with `MailApp` deliverability (TASK-01.1), and the Turnstile lifecycle with the Preview-hostname approach (TASK-05.1). These also capture the client's decision on ADR-01 to ADR-04. Shared validation and form groundwork happen alongside.
2. **Build (W2 to W4):** the route handler, Submissions Sheet, Apps Script relay, emails, bot check and form states.
3. **Verify (W5 and W6):** end-to-end and accessibility runs on Preview, then the client signs off the Preview (SDD §9 rollout step 3).
4. **Release (W7):** production relay and environment variables, merge to production, one real test submission. Rollback is a Vercel instant rollback while the Web3Forms key stays valid.
5. **Measure (W8, at least 2 weeks after W7):** compare spam against the baseline, then retire Web3Forms.

**Proposed solution (SDD v0.1, all `Proposed`):** a Next.js Route Handler (`POST /api/contact`) on Vercel validates each submission, checks a honeypot and verifies a Cloudflare Turnstile token on the server. Accepted submissions go to a Google Apps Script relay bound to a private Google Sheet. The relay stores the row, emails the owner and sends the visitor an auto-reply from the owner's Gmail (ADR-01 to ADR-04). Team size, roles, working arrangements and cadence are TBD (Q-06, Q-14).

## 6. Scope

### 6.1 In Scope

| Item | Traces (BR / FR / COMP / Backlog) |
|---|---|
| Spikes that de-risk the relay, email deliverability and Turnstile, with the client's ADR decisions recorded | ADR-01 to ADR-04, WI-01, TASK-01.1, TASK-05.1 |
| Spam protection: Turnstile widget (managed mode) plus a hidden honeypot field, verified on the server; rejected submissions produce no email, no row and no auto-reply | BR-01, FR-01 to FR-04, NFR-02, NFR-08; COMP-01, COMP-02; API-03; STORY-04, STORY-05 |
| New contact route (`app/api/contact/route.js`) with validation, size limit, error mapping and no-PII logging | FR-03, FR-04, FR-15, NFR-03; COMP-02; API-01; WI-03 to WI-05 |
| Shared validation module (`app/lib/contact/validation.js`) | FR-13, FR-15; COMP-03; ENB-02, WI-02 |
| Durable submission store: private Google Sheet plus the Apps Script relay (store first, then emails, with de-duplication and outcome columns) | BR-03, FR-08, FR-09, NFR-06; COMP-04, COMP-05; API-02; STORY-01, STORY-07 |
| Owner notification email for every stored submission (replaces the Web3Forms email) | FR-07; API-04; STORY-02 |
| Visitor auto-reply promising a reply within 2 business days, sent only after verification, rate-limited per recipient | BR-02, FR-05, FR-06, FR-15, NFR-07; API-04; STORY-03 |
| Form feedback: styled, announced success and error states; in-progress state; submit disabled while sending; input kept on error, with a mailto fallback; field-level validation | BR-04, FR-10 to FR-13, NFR-04, NFR-09; COMP-01; STORY-06, STORY-07, STORY-08 |
| Removal of the Web3Forms call and the hard-coded `access_key` from client code; secrets moved to Vercel env vars and Apps Script Script Properties | NFR-03; SDD §8, §9; WI-10, WI-17; ENB-01 |
| Configuration for every environment (Turnstile widget and keys, Vercel env vars, test Sheet and relay deployment) and the setup README `integrations/apps-script/README.md` | SDD §9, §10; WI-09, WI-17; ENB-01, TASK-01.4 |
| Manual end-to-end and accessibility verification on Preview | WI-18, WI-19; BACKLOG E2E tasks |
| Production release, plus spam measurement and Web3Forms retirement after the 2-week observation period | AC-01.4; SDD §9 rollout steps 3 to 5; WI-20, WI-21; STORY-11 |
| **Option-dependent (§6.2):** privacy note and retention purge job | NFR-05; COMP-06; WI-08, WI-15; STORY-10 (blocked, Q-11) |
| **Option-dependent (§6.2):** optional phone field | BR-06, FR-14; WI-16; STORY-09 (blocked, Q-10) |

### 6.2 Options (Option B selected)

Effort is in story points from EST-PORT-27 v0.1 §5 Totals. The points use **proposed anchors that the team hasn't calibrated** (EST A-02). **No time forecast is possible yet because there is no velocity (EST Q-01).** Calendar duration for every option is TBD (Q-06, Q-07). No contingency is included; the estimate proposes about 15% (about 8 points), not yet agreed (EST Q-07, Q-13 here).

| Option | Includes | Indicative effort / timeline (basis) | Trade-offs |
|---|---|---|---|
| **A: Must only** | All Must work items: WI-01 to WI-07, WI-09, WI-10, WI-12 to WI-14, WI-17, WI-19, WI-20. Covers spam protection, storage, owner email, auto-reply, success and error states, the disabled submit button, release | **41 points (34 to 55).** Timeline TBD, no velocity (EST §5, §6) | Leaves out field-level validation UX (WI-11), the privacy note (WI-15), the retention job (WI-08), the accessibility check (WI-18) and the **post-release spam measurement (WI-21)**. Without WI-21, the client's own acceptance criterion "Spam reduced" (AC-01.4) isn't verified inside this engagement |
| **B: Must + Should** | Option A plus WI-08 retention job, WI-11 field validation, WI-15 privacy note, WI-18 accessibility check, WI-21 spam measurement and Web3Forms retirement | **50 points (42 to 65)**, from Must 41 (34 to 55) plus Should 9 (8 to 10). Timeline TBD | Covers every BRD Must and Should requirement. The retention period and privacy wording must be decided first (Q-11) |
| **C: Full** | Option B plus WI-16 optional phone field (FR-14, Could) | **52 points (44 to 68).** Timeline TBD | Adds a field a recruiter asked for. The owner hasn't approved it yet (BRD Q-05, A-05). This is the scope the estimate and backlog assume |

**Option selected: B (client sponsor, 2026-10-01).** The phone field (Option C, STORY-09) is not in scope. The estimate and backlog still list STORY-09 as blocked; they are to be updated to Option B.

### 6.3 Out of Scope

Only the exclusions stated in the inputs:

- Building or paying for a custom backend, database server or paid SaaS plan (BRD §5.2, owner comment). The free Vercel serverless function is treated as allowed, which still has to be confirmed (A-04, Q-01).
- An admin UI inside the portfolio for viewing submissions. The owner uses the Google Sheets UI (BRD §5.2, SDD §2.3).
- CRM integration, lead scoring or automated routing of enquiries (BRD §5.2).
- Changes to other page sections (Header, About, Services, Work, Footer, Navbar) (BRD §5.2, SDD §2.3).
- Multi-language support for the form or the auto-reply (BRD §5.2).
- Fixing unrelated issues, such as the empty social links in `Footer.jsx` (BRD §5.2).
- An automated test framework. The SDD defers it to the Testing phase (SDD R-07, EST §4). Whether automated tests are needed for Done is still open (Q-15).
- Labour cost in the estimate (EST §4). Commercials are in the separate proposal.

Undecided items (phone field, retention job and privacy note, proactive failure alerts, automated tests) are listed in §16, not here.

## 7. Deliverables

All code is delivered as merged pull requests to the client's `my-portfolio` repository, following the Definition of Done in BACKLOG §3: `npm run lint` clean, no secrets in source, a green Vercel Preview build, and evidence recorded on the issue. Apps Script source is delivered in the repo at `integrations/apps-script/` and deployed to the client's Google account (A-07).

| ID | Deliverable | Format / handover | Delivers (traces) | Acceptance criteria | Accepted by |
|---|---|---|---|---|---|
| DLV-01 | Spike findings and recorded architecture decisions | Written findings on TASK-01.1 and TASK-05.1 (relay round trip, `MailApp` deliverability to an external inbox, Turnstile lifecycle, Preview-hostname approach); the client's ADR-01 to ADR-04 decision recorded for an SDD revision | WI-01, TASK-01.1, TASK-05.1; ADR-01 to ADR-04 | W1 exit criteria met (BACKLOG §4 W1): both spike outcomes recorded, and the client's decision on ADR-01 to ADR-04 recorded. If ADR-01 falls back to Option 4, the re-plan is triggered (BACKLOG A-04) | Kashaf B. |
| DLV-02 | Spam protection | Merged PRs: Turnstile widget and honeypot in `Contact.jsx`; token verification in the route; relay rejects calls without the shared secret | BR-01; FR-01 to FR-04; NFR-02, NFR-08; COMP-01, COMP-02; API-03; STORY-04, STORY-05 | AC-01.1, AC-01.2 and AC-01.3 pass on Preview; STORY-04 AC-2 and AC-3; STORY-05 AC-4 (FLOW-03); the bot check fails closed when Turnstile is unreachable (TASK-05.3); evidence on TASK-04.4 and TASK-05.6 | Kashaf B. |
| DLV-03 | Submission store and relay | Merged PRs: `app/api/contact/route.js`, `app/lib/contact/validation.js`, `integrations/apps-script/Code.gs`; private test and production `Submissions` Sheets with the SDD §7.1 header row | BR-03; FR-08, FR-09, FR-12; NFR-06; COMP-02 to COMP-05; API-01, API-02; STORY-01, STORY-07 | AC-03.1, AC-03.2 and AC-03.3 pass; AC-04.3 and STORY-07 AC-2 pass (one row per `submissionId`); evidence on TASK-01.8 and TASK-07.3 | Kashaf B. |
| DLV-04 | Owner notification email | Relay code in `Code.gs` (`MailApp`) | FR-07; NFR-06; API-04; STORY-02 | STORY-02 AC-1 to AC-3 pass on Preview (subject and content, reply goes to the visitor, a failed send is recorded `failed` in the row); evidence on TASK-02.2 | Kashaf B. |
| DLV-05 | Visitor auto-reply | Relay code in `Code.gs`; wording as agreed (Q-10, for now the BRD's suggested wording, A-10) | BR-02; FR-05, FR-06, FR-15; NFR-07; API-04; STORY-03 | AC-02.1, AC-02.2 and AC-02.3 pass, with the auto-reply received in an **external** inbox and not in spam (BACKLOG W6 exit); one auto-reply per address per hour; evidence on TASK-03.3 | Kashaf B. |
| DLV-06 | Form feedback and validation UX | Merged PRs to `Contact.jsx` | BR-04; FR-10 to FR-13; NFR-04, NFR-09; COMP-01, COMP-03; STORY-06, STORY-08 | AC-04.1, AC-04.2, AC-04.4 and AC-04.5 pass; STORY-08 AC-2 passes; both themes checked; evidence on TASK-06.3, TASK-06.4 and TASK-08.4. In Option A, AC-04.4 and STORY-08 drop out (§6.2) | Kashaf B. |
| DLV-07 | Privacy note and retention purge job (**Options B and C**) | Merged PR to `Contact.jsx`; `purgeOldSubmissions` in `Code.gs` with a monthly time-driven trigger | NFR-05; COMP-06; WI-08, WI-15; STORY-10 | STORY-10 AC-1 and AC-2 pass with the agreed retention period and wording (Q-11); evidence on TASK-10.3 | Kashaf B. |
| DLV-08 | Optional phone field (**Option C only**) | Merged PRs to `Contact.jsx`, `validation.js` and `Code.gs` | BR-06; FR-14; WI-16; STORY-09 | AC-05.1 and AC-05.2 pass; evidence on TASK-09.3 | Kashaf B. |
| DLV-09 | Configuration and setup documentation | `integrations/apps-script/README.md` (Sheet set-up, Script Properties, deployment and deployed version); list of Vercel env vars per environment; Turnstile widget configured | NFR-03; SDD §9, §10; ENB-01, TASK-01.4, WI-09, WI-17 | ENB-01 AC-1 to AC-3 pass (widget and hostnames, env vars present, secret key not `NEXT_PUBLIC_`, no key values committed); the README covers every SDD §9 rollout step 2 action; TASK-11.1 AC-2 passes (the client bundle exposes only the public site key) | Kashaf B. |
| DLV-10 | Preview verification evidence and Preview sign-off pack | Scripted manual E2E results, plus accessibility results in Options B and C (WI-18), with screenshots recorded on each E2E issue (BACKLOG §3) | WI-18, WI-19; FLOW-01 to FLOW-03; SDD §7.3, API-01 error paths | Every E2E task for the chosen option passes on Preview (BACKLOG W5 and W6 exit criteria); blocked stories are either done or marked `Withdrawn`; the client signs off the Preview (SDD §9 rollout step 3) | Kashaf B. |
| DLV-11 | Production release | Production Apps Script deployment, production env vars, merge to production | SDD §9 rollout steps 2 to 4 and rollback; WI-20; TASK-11.1 | STORY-11 AC-1 passes (one real production submission produces the row, owner email and auto-reply); TASK-11.1 AC-2 and AC-3 pass (no server secret in the bundle; rollback available and the Web3Forms key still valid) | Kashaf B. |
| DLV-12 | Spam-reduction measurement and Web3Forms retirement (**Options B and C**) | Short written comparison against the baseline (Turnstile analytics plus a review of the Sheet), recorded on TASK-11.2; Web3Forms key revoked | AC-01.4; OBJ-01; SDD §8 Observability, §9 rollout step 5; WI-21; TASK-11.2 | TASK-11.2 AC-1 (reduction recorded against the agreed target, Q-09) and AC-2 (after revocation the form still works and nothing goes to Web3Forms, if retirement is confirmed, Q-16) | Kashaf B. |

## 8. Milestones and Timeline

**No dates are given in any input** (EST §6 "Forecast TBD", BACKLOG A-14). Milestones are tied to the backlog waves. Calendar targets are TBD until the delivery team, velocity, start date and target date are known (Q-06, Q-07).

| ID | Milestone | Deliverables | Target (date / relative / TBD) | Basis |
|---|---|---|---|---|
| MS-01 | Decisions de-risked; ADRs decided | DLV-01 | End of W1; date TBD (Q-07) | BACKLOG §4 W1 exit criteria |
| MS-02 | Core build complete on Preview: relay deployed, emails and guards in place | DLV-09 (test environments and README), and DLV-02 to DLV-06 built but not yet accepted | End of W4; date TBD | BACKLOG §4 W2 to W4 exit criteria |
| MS-03 | Preview accepted | DLV-02 to DLV-08 (per the chosen option), DLV-10 | End of W6; date TBD | BACKLOG §4 W5 and W6 exit criteria; SDD §9 rollout step 3 |
| MS-04 | Production release | DLV-09 (production configuration), DLV-11 | End of W7; date TBD | BACKLOG §4 W7; SDD §9 rollout step 4 |
| MS-05 | Spam reduction measured; Web3Forms retired (Options B and C) | DLV-12 | At least 2 weeks after MS-04 (W8) | BACKLOG §4 W8; SDD §9 rollout step 5; EST §6 calendar items |

Critical path (BACKLOG §4): TASK-01.1, TASK-01.2, TASK-01.3, TASK-03.1, TASK-03.2, TASK-03.3, TASK-11.1, TASK-11.2. The relay chain (COMP-04) sets the pace. The client-owned steps in §10 sit on it.

## 9. Roles and Responsibilities

### 9.1 Delivery team

The team's size, names and allocation aren't given in any input. BACKLOG A-03 assumes **one developer, Kashaf B.**, which **conflicts with this engagement**, where the agency builds and Kashaf B. is the client. This is raised as Q-06; the upstream backlog hasn't been changed. The roles below are the ones the backlog work needs. Who fills them, and how much time each gets, is TBD.

| Role | Responsibilities | Allocation |
|---|---|---|
| Delivery lead | Plan the waves, report status, manage risks and dependencies, run change control, submit deliverables for acceptance | TBD (Q-06) |
| Full-stack developer | FE, BE and INFRA tasks: `Contact.jsx`, route handler, validation module, Apps Script relay, configuration, spikes | TBD (Q-06) |
| QA (may be the developer) | Scripted manual E2E and accessibility runs on Preview; evidence on each issue | TBD (Q-06) |

### 9.2 Client team

| Role | Responsibilities | Decision authority |
|---|---|---|
| Kashaf B., portfolio owner (only named stakeholder, BRD §6) | Approve the BRD, SDD and estimate; decide the ADRs, the scope option and content questions; complete account steps that only the owner can do; review and accept deliverables; approve changes | Final approver for scope, deliverables and changes (assumed, A-01 / Q-02) |

## 10. Client Responsibilities and Dependencies

"Impact if late" assumes the critical path in §8. Turnaround times for decisions and reviews are TBD (Q-13).

| ID | Client provides / does | Needed by | Impact if late |
|---|---|---|---|
| CR-01 | Approve, or explicitly accept, BRD-PORT-27, SDD-PORT-27 and EST-PORT-27, and decide ADR-01 to ADR-04, including whether a free Vercel function is allowed (BRD Q-04) | MS-01 (end of W1). Approval of the BRD and estimate is also needed before this document can be reissued as an SoW | W2 onwards is blocked (BACKLOG Q-01): day-for-day delay to MS-02 and every later milestone. Choosing ADR-01 Option 4 means a re-plan and re-estimate (EST R-01, BACKLOG A-04) |
| CR-02 | Give the delivery team access to the `my-portfolio` repository and the Vercel project (Preview and Production env vars, deployments, logs) | Start of W1 (repo); W2 (Vercel env vars, ENB-01) | No work can be merged or tested on Preview: day-for-day delay to MS-01 and MS-02 |
| CR-03 | Create, or grant access to, a free Cloudflare account and the Turnstile widget with the agreed hostnames; provide the site and secret keys securely | W2 (ENB-01) | TASK-05.2 and TASK-05.4 can't start: day-for-day delay to MS-02 |
| CR-04 | Using the owner's Google account: create the test and production `Submissions` Sheets (or let the team create them in the owner's Drive), authorise the Apps Script `MailApp` and `SpreadsheetApp` scopes, and deploy the web app as "Execute as: Me" | Test: W2 (TASK-01.2) and W4 (TASK-01.4). Production: W7 (TASK-11.1) | On the critical path: day-for-day delay to MS-02 (test) or MS-04 (production) |
| CR-05 | Content and policy decisions: final auto-reply wording, sender name and message copy (Q-10); retention period and privacy-note wording (Q-11); include the phone field or not (Q-08); silent drop for honeypot hits and "success" when stored but an email failed (Q-12) | Auto-reply: W4 (TASK-03.1). Phone, retention and privacy: W5 (STORY-09, STORY-10). Behaviour rules: W3 (TASK-04.2, TASK-01.6) | Auto-reply ships with the BRD's suggested wording (A-10). STORY-09 and STORY-10 stay blocked, which delays MS-03 or forces them to `Withdrawn` |
| CR-06 | Count current weekly spam to set a baseline, and agree the reduction target (Q-09) | Counting starts at least about 1 week before MS-04 (EST §6); the target is needed before MS-05 | AC-01.4 can't be tested and MS-05 can't close |
| CR-07 | Keep the current Web3Forms key valid until MS-05, and confirm whether Web3Forms is retired (Q-16) | From now until MS-05 | Without a valid key there is no rollback path for MS-04 (TASK-11.1 AC-3) and the release is at risk |
| CR-08 | Confirm hosting on Vercel Hobby from this repo, and that its non-commercial terms suit the client's use (Q-17) | Before MS-04 | Release blocked, or a change request for a paid plan or ADR-01 Option 4 (EST R-07) |
| CR-09 | Review each deliverable submitted for acceptance and give a decision within the agreed window (TBD, Q-13), including the Preview sign-off | Each submission; MS-03 for the Preview sign-off | Day-for-day delay to the milestone that depends on the acceptance |
| CR-10 | Answer open questions in §16 marked "client" within the agreed turnaround (TBD, Q-13) | As each question's "Blocks" column shows | Work stays blocked, or goes ahead on the recorded assumptions (§11) and needs rework if the answer differs |

## 11. Assumptions

| ID | Assumption | Impact if wrong | Source |
|---|---|---|---|
| A-01 | Kashaf B. is the client's sole decision-maker, acceptance owner and signatory | Approvals and acceptance go through other people; §9.2 and the approvals table change | BRD §6 (only named stakeholder); unconfirmed, Q-02 |
| A-02 | Scope, deliverables and milestones are based on the **draft** BRD, SDD, EST and BACKLOG v0.1, with every `Proposed` ADR at its recommended option (ADR-01 Option 2, ADR-02 Option 1, ADR-03 Option 1, ADR-04 Option 1) | A change of ADR or requirements means a revision of this document, with re-estimation and re-planning (EST R-10) | SDD A-01, EST A-01, BACKLOG A-01 |
| A-03 | Spam means automated or bot submissions; manual human spam is a secondary concern | Turnstile and the honeypot won't help; content filtering would be a change request | BRD A-02 |
| A-04 | A free Vercel serverless function counts as "not paying for a backend" | ADR-01 falls back to Option 4 (Apps Script only); the route-handler work is re-planned (EST R-01) | BRD A-03, SDD A-03 |
| A-05 | An occasional interactive Turnstile checkbox for suspicious traffic is acceptable | Invisible-only mode lets more spam through; OBJ-01 is at risk | SDD A-04, BRD Q-02 |
| A-06 | Google Sheets is acceptable as the store, with Google as a data processor; the owner has no custom email domain, and sending from the personal Gmail address is acceptable | A different store or email service, which needs a new ADR, a re-estimate and possibly cost | SDD A-05, A-06 |
| A-07 | The Apps Script relay runs on, and sends mail from, the **client's** consumer Google account. The production deployment and production env vars are set up only in the release task (TASK-11.1) | Ownership of credentials, deployment steps and CR-04 change | SDD ADR-04, BACKLOG A-13 |
| A-08 | Peak volume stays below about 50 accepted submissions a day, the free-tier email ceiling | Emails fail above the ceiling; a domain plus a transactional email service needs a new ADR and estimate (EST R-08) | EST A-08 |
| A-09 | Testing is scripted manual E2E on Vercel Preview; no automated test framework is added in PORT-27 | Automated tests would be unestimated extra work (change request) | SDD R-07, EST A-05, BACKLOG A-05; Q-15 |
| A-10 | Until Q-10 is answered, the auto-reply uses the BRD's suggested wording, the owner's name as sender, and a 500-character plain-text copy of the message, limited to one per address per hour | Small change to TASK-03.1 and TASK-03.2 | BRD Q-06, SDD A-09, BACKLOG A-08 |
| A-11 | Honeypot hits are silently dropped with a fake success; if the row is stored but an email fails, the visitor sees success and the failure shows in the Sheet | Behaviour of TASK-04.2 and TASK-01.6 changes | SDD A-07, A-08, BACKLOG A-09; Q-12 |
| A-12 | Vercel Preview uses Cloudflare's test keys, pending TASK-05.1 | ENB-01 and the E2E preconditions change | BACKLOG A-07; EST Q-09 |
| A-13 | "2 business days" is a fixed message (Monday to Friday, owner's time zone), not a tracked service level that the delivery team monitors | A tracking feature would be a change request | BRD A-04 |
| A-14 | Web3Forms is on a free plan today, and its production key is held outside the repo | Current-state analysis changes; any cost isn't covered here | BRD A-01, EST A-12 |
| A-15 | No contingency is included in the effort ranges in §6.2 | Ranges are optimistic while the ADRs are `Proposed` (EST proposes about 15%) | EST A-11; Q-13 |

## 12. Acceptance Process

1. **Submission:** the delivery lead submits each deliverable once its backlog tasks meet the Definition of Done (BACKLOG §3). The submission links the merged PRs and the E2E evidence (results and screenshots on the issue) for each acceptance criterion in §7.
2. **Review:** Kashaf B. reviews on Vercel Preview (DLV-02 to DLV-10) or in production (DLV-11, DLV-12) against the criteria in §7. **Review window: TBD (Q-13).**
3. **Acceptance:** written acceptance (for example a comment or approval on the issue, or an email) from Kashaf B. **No deemed acceptance applies**, because none was specified.
4. **Rejection:** the client lists which acceptance criteria failed. The delivery team fixes them and resubmits. A failure caused by a change in the requirements, not a defect, goes through change control (§14).
5. **Preview sign-off at MS-03** is the gate for the production release (SDD §9 rollout step 3).

## 13. Governance and Communication

None of this is given in the inputs. Every item is **TBD (Q-14)**:

- **Status cadence and format:** TBD, for example a short written update per wave against the BACKLOG §4 exit criteria.
- **Steering and escalation:** delivery lead to Kashaf B. Delivery-side escalation contact TBD.
- **Decision log:** ADR decisions recorded in the SDD (BACKLOG W1 exit criteria); scope decisions recorded in this document's change log. Where other decisions are logged is TBD.
- **Reporting:** progress against waves and milestones, risks and blocked items (BACKLOG §2 "Blocked"), and status of client responsibilities (§10).
- **Working arrangements** (communication channel, meeting times, time zone, tracking in GitHub Issues: BACKLOG Q-09): TBD.

## 14. Change Control

1. **Request:** either party raises a change request in writing (channel TBD, Q-14), describing the change and why it's needed. This includes any answer to §16 that moves scope beyond the assumptions in §11.
2. **Assessment:** the delivery team assesses the effect on scope, effort (points against EST-PORT-27), milestones, risks and free-tier limits, and updates the estimate and backlog where needed.
3. **Approval:** Kashaf B. approves or rejects it in writing (A-01). Commercial effects are handled through the commercial proposal or agreement, not here.
4. **Recording:** an approved change becomes a new version of this document with a change-log row and a change reference (`CHG-xx`, so it doesn't clash with `CR-` client responsibilities). New IDs are appended. Removed scope is marked `Withdrawn (change CHG-xx)`, never deleted.

## 15. Risks

| ID | Risk | Likelihood | Impact | Mitigation | Owner |
|---|---|---|---|---|---|
| R-01 | The client rejects the Vercel function or changes ADR-01, forcing the Apps Script-only fallback | Med | High | Decide CR-01 before W2; spike TASK-01.1 (EST R-01) | Client (decision) / Delivery lead |
| R-02 | Apps Script behaviour (302 redirect, cold start, locking and de-duplication) costs more than planned | Med | Med | Spike first; test deployment in W4 (EST R-02) | Delivery |
| R-03 | The Turnstile widget lifecycle and `siteverify` are new to the codebase, and Preview hostnames may fail verification | Med | Med | Cloudflare test keys from day one; TASK-05.1 decides the Preview approach (EST R-03, R-11) | Delivery |
| R-04 | No team, velocity, start date or deadline, so milestones can't be dated or checked against a deadline | High | Med | Answer Q-06 and Q-07; reissue EST and this document with dates (EST R-04) | Client / Delivery lead |
| R-05 | **Client-dependency delays:** owner-only steps (Cloudflare, Google authorisation and deployment, Vercel env vars) and decisions sit on the critical path | Med | Med | Do CR-03 and CR-04 early; batch the questions; agree turnaround times (Q-13) (EST R-06) | Client |
| R-06 | The draft BRD and SDD change after review | Med | Med | Approve the BRD, SDD and estimate together (CR-01); change control (§14) (EST R-10) | Client / Delivery lead |
| R-07 | Free-tier ceiling: the Gmail limit of 100 recipients a day is reached during a spam wave or growth | Low | Med | Block spam before the relay; outcome columns in the Sheet; confirm volume (Q-18) (EST R-08) | Delivery |
| R-08 | Vercel Hobby non-commercial terms may not suit a freelance portfolio | Low | Med | Client confirms (CR-08, Q-17) (EST R-07) | Client |
| R-09 | Auto-replies land in spam folders, or the auto-reply is abused to send email to arbitrary addresses | Med | Med | Send only after server verification; rate limit; Gmail-authenticated sender; deliverability check in the spike (BRD R-02, R-04) | Delivery |
| R-10 | "Spam reduced" can't be measured because there's no baseline or target | High | Low | Start counting now (CR-06); agree a target (Q-09) (BRD R-07) | Client |
| R-11 | Manual testing only, so regressions surface late | Med | Med | Keep the validation module pure; full manual matrix; decide Q-15 (EST R-05) | Delivery |
| R-12 | The backlog's capacity assumption (the owner builds it all, BACKLOG A-03) doesn't match an agency engagement, so the waves and lanes may need re-planning | High | Low | Confirm the team (Q-06); re-plan the lanes in BACKLOG v0.2 | Delivery lead |
| R-13 | A honeypot false positive from browser autofill silently drops a real enquiry | Low | High | `autoComplete="off"`, an uncommon field name, an E2E autofill check (STORY-04 AC-3) (SDD R-06) | Delivery |
| R-14 | Storing visitors' personal data in a third-party Sheet without a notice or retention policy creates privacy exposure | Low | Med | Privacy note, private Sheet and retention job (DLV-07); in Option A these drop out | Client (decision, Q-11) |

## 16. Open Questions

| ID | Question | Ask (client / delivery) | Blocks |
|---|---|---|---|
| Q-01 | Will you approve, or explicitly accept, BRD-PORT-27 v0.1 and EST-PORT-27 v0.1 (and SDD-PORT-27 with ADR-01 to ADR-04), so this can be reissued as a firm SoW? Or do you want the SoW issued now on the drafts, with the gaps visible? Is a free Vercel function OK (BRD Q-04)? | Client | SoW mode; MS-01; CR-01 |
| Q-02 | What legal or trading name should appear for the client, and is Kashaf B. the sole signatory and acceptance owner? | Client | §1, approvals, A-01 |
| Q-03 | Delivery organisation name and delivery-side signatory? | Delivery | §1, approvals |
| Q-04 | Which MSA or contract governs this work (reference, date)? | Client and delivery | §17; signature |
| Q-05 | Reference of the commercial proposal? | Delivery | §1, §17 |
| Q-06 | Delivery team: size, roles, names and allocation? (BACKLOG A-03 assumes the owner builds everything, which conflicts with this engagement.) Velocity or capacity, to turn points into time (EST Q-01)? | Delivery | §9.1; dates in §8; R-04, R-12 |
| Q-07 | Planned start date and any target release date for PORT-27 (EST Q-03, BACKLOG Q-10)? | Client | Dates in §8; deadline fit |
| Q-08 | Which scope option: A (Must), B (Must + Should) or C (Full, with the phone field)? Specifically, should the phone field be in PORT-27 or a separate ticket (BRD Q-05)? | Client | §6.2; DLV-06 to DLV-08, DLV-12; STORY-09 |
| Q-09 | What is today's weekly spam count, and what reduction target counts as "spam reduced" (BRD Q-01)? Can counting start now? | Client | AC-01.4; DLV-12; MS-05 |
| Q-10 | Final auto-reply wording, sender name, and full, truncated or no copy of the message (BRD Q-06, SDD Q-07)? Is "within 2 business days" a firm promise? | Client | DLV-05 (assumed meanwhile, A-10) |
| Q-11 | Retention period for stored submissions, and the privacy-note wording (BRD Q-07)? | Client | DLV-07; STORY-10 |
| Q-12 | Confirm the silent drop for honeypot hits, and "success" shown when the row is stored but an email failed (BRD Q-09, SDD Q-08)? Is an occasional Turnstile checkbox acceptable (BRD Q-02)? | Client | DLV-02, DLV-03 (assumed, A-05 and A-11) |
| Q-13 | Turnaround times: how quickly will you answer questions and review deliverables (the acceptance window)? Will you accept a visible contingency buffer of about 15% (EST Q-07)? | Client | §10, §12; A-15 |
| Q-14 | Governance and working arrangements: status cadence, channel, escalation contacts, time zone, and whether to track work as GitHub Issues (BACKLOG Q-09)? | Client and delivery | §13, §14 |
| Q-15 | Does Done for PORT-27 need automated tests (for example Playwright, or unit tests for the validation module)? If yes, it's a change request with an SDD update and a re-estimate (EST Q-08) | Client | DLV-10; A-09 |
| Q-16 | OK to retire Web3Forms entirely after the two-week overlap (SDD Q-02)? Which Web3Forms plan are you on (EST Q-11)? | Client | DLV-12; CR-07 |
| Q-17 | Confirm production hosting on Vercel Hobby from this repo, and that its terms suit your use (SDD Q-10) | Client | MS-04; CR-08 |
| Q-18 | Expected peak enquiries a day, and do you own a custom email domain (SDD Q-04)? | Client | A-06, A-08 |
| Q-19 | Should the owner get a proactive alert when an owner email or auto-reply fails, beyond the Sheet's outcome columns (EST Q-10)? It isn't in the current design | Client (decision); delivery (SDD update) | Possible change request; NFR-06 |
| Q-20 | **Upstream gaps found while scoping (not changed here):** (a) the Turnstile spike TASK-05.1 is in the backlog but not in the estimate, so it needs points in EST v0.2; (b) the backlog's one-developer capacity assumption (A-03) needs updating for the agency team; (c) STORY-11 is Must, but its measurement task (TASK-11.2 / WI-21) is Should, while AC-01.4 belongs to a Must user story (US-01); confirm the intended priority | Delivery (EST/BACKLOG author), client to confirm (c) | EST v0.2, BACKLOG v0.2; Option A content |

## 17. Legal and Commercial

- **Legal:** this document is governed by the MSA or contract **TBD (Q-04)**. Liability, IP ownership, confidentiality, warranties, data protection and termination are as set out in that agreement; this document doesn't define them. **Legal review is required** before signature.
- **Commercial:** pricing, rates and payment terms are in the separate commercial proposal, **ref TBD (Q-05)**. This document contains none. The client's zero-running-cost constraint (§4) is a requirement on the solution, not a commercial term.
