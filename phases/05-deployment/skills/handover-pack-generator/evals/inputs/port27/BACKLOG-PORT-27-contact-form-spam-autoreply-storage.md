# Backlog: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | BACKLOG-PORT-27 |
| Project | my-portfolio (`sample-portfolio`, Next.js) |
| Version | 0.1 (Draft) |
| Status | Draft — for team refinement. Built on **draft** inputs in which all four ADRs are `Proposed` (A-01) |
| Date | 2026-10-20 |
| Prepared by | Generated with Claude, to be reviewed by Kashaf B. |
| Traces to | BRD-PORT-27 v0.1 (Draft, pending stakeholder review) · SDD-PORT-27 v0.1 (Draft, pending review; ADR-01–ADR-04 `Proposed`) · EST-PORT-27 v0.1 (Draft, for team refinement) · STD-my-portfolio: **none** (no `docs/standards/CODING-STANDARDS.md`, A-02) |
| GitHub | Not created (non-interactive run; no go-ahead given, Q-09) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-20 | Claude (draft) | Initial backlog from BRD/SDD/EST-PORT-27 v0.1. Non-interactive run: clarifying questions recorded in §9 and answered with assumptions in §8. |

**Approvals** (once approved, IDs are permanent; re-planning appends IDs and marks dropped ones `Withdrawn`)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| Kashaf B. | Owner / Tech lead | Pending | |

## 2. Summary

- **Stories:** 11 · **Tasks:** 42 (FE 12, BE 13, DB 1, E2E 11, INFRA 3, SPIKE 2) · **Enablers:** 2 (ENB-01, ENB-02) · 44 workable issues in total, each ≤ ½ day.
- **Waves:** 8 (W1–W8). W8 starts two calendar weeks after W7 (spam observation period).
- **Critical path:** TASK-01.1 → TASK-01.2 → TASK-01.3 → TASK-03.1 → TASK-03.2 → TASK-03.3 → TASK-11.1 → TASK-11.2 (8 issues ≈ 4 dev-days of effort + 2 weeks of calendar observation). See §4.
- **Estimate cross-check:** 44 half-day-or-less issues against **52 points (44–68)** in EST-PORT-27. With no velocity (EST Q-01), points can't be converted to days, so this is a relative check (≈ 1.2 pts per issue on average). Notable differences, **flagged, not re-estimated**:
  - **WI-19 (3 pts) → 10 E2E tasks.** The manual test matrix is split per story so each story's ACs are verified as it lands. Many of these runs will take well under ½ day, but the split makes testing look larger than the 3 points. If Playwright is adopted (Q-07), this grows further and needs re-estimating.
  - **WI-16 (2 pts, Could) → 3 tasks.** Slightly above the average ratio. It's an end-to-end slice across COMP-01, COMP-03 and COMP-04.
  - **WI-05 (3 pts) → 1 task**, and **WI-12 (5 pts, 3–8) → 2 tasks** after the spike. These are dense for ½ day each. If TASK-05.1 or TASK-01.1 shows more complexity, split them further (by happy path vs error path).
  - **Unestimated work added:** TASK-05.1 (SPIKE, ≤ ½ day) for `Proposed` ADR-02 and the Turnstile-on-Preview design gap (EST Q-09). The estimate has no spike for ADR-02. Its points need adding in EST v0.2.
- **Blocked:** STORY-09 (TASK-09.1–09.3, Q-04 phone field), STORY-10 (TASK-10.1–10.3, Q-05 retention and privacy wording), TASK-11.2 (Q-03 spam baseline and target). Everything that rests on a `Proposed` ADR depends on SPIKE TASK-01.1 or TASK-05.1, whose output includes the owner's ADR decision (Q-01).
- **Not created as issues (gaps, see §7 and §9):** proactive owner alerting for email failures (EST Q-10 / Q-11 here) and automated test framework (EST Q-08 / Q-07 here) — neither is in the design.

## 3. Definition of Ready and Definition of Done

There is no `CODING-STANDARDS.md` in the repo (A-02), so these are the skill defaults, **marked as assumptions** and adapted to the SDD's "no test framework" position (SDD R-07, A-05):

- **Ready (A-02):**
  - 2–4 testable Given/When/Then ACs.
  - Dependencies done, or mocked against the agreed contract (API-01, API-02 in the SDD).
  - Trace IDs present (FR/AC/COMP/API/FLOW/WI).
  - For tasks resting on a `Proposed` ADR: the related SPIKE (TASK-01.1 or TASK-05.1) has recorded the owner's decision.
  - A short spec approved before coding.
  - Sized ≤ ½ day.
- **Done (A-02, A-05):**
  - All ACs pass. Story ACs are verified by the story's `E2E` task, run as a **scripted manual run on Vercel Preview** (with results and screenshots recorded on the issue) until Q-07 decides whether Playwright is adopted.
  - `npm run lint` clean; no secrets in source (NFR-03).
  - Self-review or code review approved; Vercel Preview build green; merged.
  - Docs updated where the task touches them (e.g. `integrations/apps-script/README.md`).
  - Relay (Apps Script) changes are redeployed to the **test** deployment using the README procedure from TASK-01.4.

## 4. Wave Plan

```mermaid
flowchart LR
  subgraph W1[W1: Decisions de-risked, shared groundwork]
    T0101[TASK-01.1 SPIKE relay+MailApp]
    T0501[TASK-05.1 SPIKE Turnstile]
    E02[ENB-02 Validation module]
    T0401[TASK-04.1 FE honeypot input]
    T0601[TASK-06.1 FE status region]
    T0801[TASK-08.1 FE labelled fields]
  end
  subgraph W2[W2: Contracts and store in place]
    E01[ENB-01 Turnstile config]
    T0102[TASK-01.2 DB Submissions Sheet]
    T0105[TASK-01.5 BE route core]
    T0107[TASK-01.7 FE submit to API-01]
  end
  subgraph W3[W3: Core paths built]
    T0103[TASK-01.3 BE relay append]
    T0106[TASK-01.6 BE route to relay]
    T0402[TASK-04.2 BE honeypot drop]
    T0502[TASK-05.2 BE token verify]
    T0504[TASK-05.4 FE widget render]
    T0602[TASK-06.2 FE error states]
    T0701[TASK-07.1 FE sending state]
    T0802[TASK-08.2 FE client validation]
  end
  subgraph W4[W4: Relay deployed, emails and guards]
    T0104[TASK-01.4 INFRA relay test deploy]
    T0201[TASK-02.1 BE owner notification]
    T0301[TASK-03.1 BE auto-reply]
    T0403[TASK-04.3 BE relay secret]
    T0503[TASK-05.3 BE fail closed]
    T0505[TASK-05.5 FE token lifecycle]
    T0702[TASK-07.2 BE relay dedupe]
    T0803[TASK-08.3 FE server field errors]
  end
  subgraph W5[W5: Must/Should stories verified on Preview]
    T0302[TASK-03.2 BE auto-reply guards]
    T0108[TASK-01.8 E2E stored]
    T0202[TASK-02.2 E2E owner email]
    T0404[TASK-04.4 E2E honeypot]
    T0506[TASK-05.6 E2E bot check]
    T0603[TASK-06.3 E2E feedback]
    T0604[TASK-06.4 E2E a11y]
    T0703[TASK-07.3 E2E duplicates]
    T0804[TASK-08.4 E2E field errors]
    T0901[TASK-09.1 BE phone - Blocked]
    T0902[TASK-09.2 FE phone - Blocked]
    T1001[TASK-10.1 FE privacy note - Blocked]
    T1002[TASK-10.2 BE retention purge - Blocked]
  end
  subgraph W6[W6: Remaining stories verified]
    T0303[TASK-03.3 E2E auto-reply]
    T0903[TASK-09.3 E2E phone - Blocked]
    T1003[TASK-10.3 E2E retention - Blocked]
  end
  subgraph W7[W7: Production release]
    T1101[TASK-11.1 INFRA release]
  end
  subgraph W8[W8: +2 weeks, spam measured]
    T1102[TASK-11.2 INFRA spam check + retire Web3Forms]
  end

  T0101 --> T0102 & T0105 & T0107 & T0106
  T0501 --> E01
  E02 --> T0105 & T0802 & T0901
  T0401 --> T0107 & T0404
  T0601 --> T0602
  T0801 --> T0802
  E01 --> T0502 & T0504
  T0102 --> T0103
  T0105 --> T0106 & T0402 & T0502 & T0803
  T0107 --> T0504 & T0602 & T0701 & T0802
  T0103 --> T0104 & T0201 & T0301 & T0403 & T0702 & T1002
  T0502 --> T0503
  T0504 --> T0505
  T0802 --> T0803
  T0301 --> T0302 --> T0303
  T0201 --> T0202 & T0901
  T0104 --> T0108 & T0202 & T0303 & T0404 & T0506 & T0603 & T0703 & T0804 & T1002 & T0903
  T0106 --> T0108
  T0402 & T0403 --> T0404
  T0503 & T0505 --> T0506
  T0505 --> T0108 & T0604
  T0602 --> T0603 & T0604 & T0703
  T0701 & T0702 --> T0703
  T0803 --> T0804 & T0604 & T0902
  T0901 & T0902 --> T0903
  T1001 & T1002 --> T1003
  T0108 & T0202 & T0303 & T0404 & T0506 & T0603 & T0604 & T0703 & T0804 --> T1101
  T0506 --> T0303
  T0601 --> T1001
  T0106 --> T0901
  E01 --> T1101
  T0403 --> T1101
  T0903 -. if not Withdrawn .-> T1101
  T1003 -. if not Withdrawn .-> T1101
  T1101 --> T1102

  classDef blocked fill:#fde2e2,stroke:#c0392b
  class T0901,T0902,T0903,T1001,T1002,T1003,T1102 blocked
```

Lane note: almost every FE task edits `app/components/Contact.jsx` and the relay BE tasks edit `integrations/apps-script/Code.gs`. Tasks in the same wave touching the same file are logically parallel but should be merged one at a time (small PRs, rebase between them).

### W1: Decisions de-risked; shared groundwork ready
| Lane | Issues (parallel) |
|---|---|
| SPIKE | TASK-01.1 (ADR-01/03/04), TASK-05.1 (ADR-02, Q-08) |
| BE | ENB-02 (COMP-03 validation module) |
| FE | TASK-04.1, TASK-06.1, TASK-08.1 |

**Exit criteria:**
- [ ] TASK-01.1 and TASK-05.1 outcomes recorded, and the owner's decision on ADR-01–ADR-04 recorded in the SDD (Q-01). If ADR-01 falls back to Option 4, stop and re-plan W2–W4 (A-04).
- [ ] `validateSubmission` merged and returns the documented field errors for the SDD §7.1 limits.
- [ ] Honeypot input, status region and labelled fields merged; the existing Web3Forms form still works (no regression on production).

### W2: Contracts and store in place
| Lane | Issues (parallel) |
|---|---|
| INFRA / DB | ENB-01, TASK-01.2 |
| BE | TASK-01.5 |
| FE | TASK-01.7 (against an API-01 mock) |

**Exit criteria:**
- [ ] `POST /api/contact` deployed to a Vercel Preview and returns 400/413 for bad input and `200 {ok:true}` for valid input (relay call stubbed).
- [ ] Contact form on Preview posts JSON to `/api/contact`; no request goes to `api.web3forms.com`; no `access_key` literal in source.
- [ ] Test and production `Submissions` Sheets exist with the §7.1 header row; Turnstile widget and keys exist; Preview and local env vars set.

### W3: Core paths built
| Lane | Issues (parallel) |
|---|---|
| BE (route) | TASK-01.6, TASK-04.2, TASK-05.2 |
| BE (relay) | TASK-01.3 |
| FE | TASK-05.4, TASK-06.2, TASK-07.1, TASK-08.2 |

**Exit criteria:**
- [ ] Relay appends a row to the test Sheet when run against a sample payload.
- [ ] Route on Preview rejects a missing/invalid token with 403 and silently drops honeypot hits.
- [ ] Form on Preview shows the Turnstile widget, sending state, styled error state on a forced failure, and inline client-side field errors.

### W4: Relay deployed; emails and guards in place
| Lane | Issues (parallel) |
|---|---|
| INFRA | TASK-01.4 |
| BE (relay) | TASK-02.1, TASK-03.1, TASK-04.3, TASK-07.2 |
| BE (route) | TASK-05.3 |
| FE | TASK-05.5, TASK-08.3 |

**Exit criteria:**
- [ ] Test relay deployment live; `CONTACT_RELAY_URL`/`CONTACT_RELAY_SECRET` set for Preview and local; README describes setup and the deployed version.
- [ ] One manual submission on Preview produces a row with `ownerNotification=sent` and `autoReply=sent`.
- [ ] Relay ignores a call without the secret; a repeated `submissionId` returns `duplicate:true`.

### W5: Must and Should stories verified on Preview
| Lane | Issues (parallel) |
|---|---|
| QA (E2E) | TASK-01.8, TASK-02.2, TASK-04.4, TASK-05.6, TASK-06.3, TASK-06.4, TASK-07.3, TASK-08.4 |
| BE | TASK-03.2, TASK-09.1 (Blocked Q-04), TASK-10.2 (Blocked Q-05) |
| FE | TASK-09.2 (Blocked Q-04), TASK-10.1 (Blocked Q-05) |

**Exit criteria:**
- [ ] E2E runs for STORY-01, 02, 04, 05, 06, 07, 08 pass on Preview, with results recorded on each issue.
- [ ] Auto-reply guards merged and redeployed to the test relay.
- [ ] Q-04 and Q-05 answered; blocked tasks either done or marked `Withdrawn`.

### W6: Remaining stories verified
| Lane | Issues (parallel) |
|---|---|
| QA (E2E) | TASK-03.3, TASK-09.3 (Blocked Q-04), TASK-10.3 (Blocked Q-05) |

**Exit criteria:**
- [ ] STORY-03 E2E passes on Preview (auto-reply received in an external inbox, not spam).
- [ ] STORY-09 and STORY-10 E2E pass, or the stories are `Withdrawn`.
- [ ] Owner signs off the Preview (SDD §9 rollout step 3).

### W7: Production release
| Lane | Issues |
|---|---|
| INFRA | TASK-11.1 |

**Exit criteria:**
- [ ] Production relay deployed and production env vars set; site merged to production.
- [ ] One real production submission produces the row, owner email and auto-reply.
- [ ] Rollback path confirmed (Web3Forms key still valid).

### W8: Spam reduction measured (≥ 2 weeks after W7)
| Lane | Issues |
|---|---|
| INFRA / owner | TASK-11.2 (Blocked Q-03 until a baseline exists) |

**Exit criteria:**
- [ ] Spam comparison against the baseline recorded (AC-01.4).
- [ ] Web3Forms key retired (if Q-14 confirms), and the old form removed from the Web3Forms account.

### Critical Path

**TASK-01.1 (W1) → TASK-01.2 (W2) → TASK-01.3 (W3) → TASK-03.1 (W4) → TASK-03.2 (W5) → TASK-03.3 (W6) → TASK-11.1 (W7) → TASK-11.2 (W8, +2 weeks).**

The relay (COMP-04) chain sets the pace: decision → Sheet → append → auto-reply → guards → verification. Ways to shorten it:
- **Answer Q-01 now** (approve ADR-01/03/04 before the spike ends) so TASK-01.2 can run alongside TASK-01.1 in W1 — saves one wave.
- **Build the relay against the spike's throwaway test Sheet** instead of waiting for TASK-01.2.
- **Fold TASK-03.2 into TASK-03.1** if TASK-01.1 shows MailApp/CacheService are straightforward (would make TASK-03.1 tight for ½ day).
- **Start the spam baseline count now** (Q-03), so W8 isn't held up by a missing baseline. The two-week observation is calendar time and can't be compressed.

### Capacity

**Unknown, see Q-02.** Assumed (A-03): **one developer (Kashaf B.)** doing FE, BE, INFRA and QA, plus the owner-only account steps (Cloudflare, Google, Vercel). With one person, waves are a sequencing aid, not parallel lanes: W5 (13 issues) is the largest and is mostly E2E runs. The bottleneck role is the owner, for decisions (Q-01, Q-03–Q-06) and manual account steps (ENB-01, TASK-01.2, TASK-01.4, TASK-11.1). With two developers (FE + full-stack), W3–W5 would split cleanly into a FE lane and a BE/relay lane.

## 5. Stories and Tasks

Ordered by story; each issue's wave is in its header. BRD `AC-` IDs are reused in story ACs; ACs marked *(derived)* come from the cited FR/SDD element because the BRD has no AC for it.

---

### STORY-01: A genuine enquiry is saved in the Submissions Sheet
- **Type:** Story · **Priority:** Must · **Wave:** W1–W5 · **Size:** 8 tasks · **Status:** Ready
- **Traces to:** US-03, FR-08, FR-09, AC-03.1, AC-03.2, AC-03.3, COMP-01, COMP-02, COMP-04, COMP-05, API-01, API-02, FLOW-01, ADR-01, ADR-03, WI-01, WI-03, WI-05, WI-06, WI-09, WI-10, WI-17, WI-19
- **Depends on:** ENB-02, ENB-01 · **Blocks:** STORY-02, STORY-03, STORY-11
- **INVEST:** ✓ (walking skeleton: form → route → relay → Sheet)

**User story:** As the site owner, I want all genuine submissions saved outside my inbox so that I can look back at them later.
**Demonstrable outcome:** submit the form on Preview and show the new row in the Sheet; delete the owner email and the row is still there; sort, filter and export CSV.
**Tasks:** TASK-01.1 (SPIKE), TASK-01.2 (DB), TASK-01.3 (BE), TASK-01.4 (INFRA), TASK-01.5 (BE), TASK-01.6 (BE), TASK-01.7 (FE), TASK-01.8 (E2E)

**Acceptance criteria**
- **AC-03.1** Given a valid submission, when it is accepted, then a record with name, email, message, phone (if given) and submission timestamp appears in the Submissions Sheet.
- **AC-03.2** Given the owner deletes the notification email, when they open the Submissions Sheet, then the submission is still present.
- **AC-03.3** Given multiple stored submissions, when the owner opens the Sheet, then they can sort/filter by date and export them as CSV.

#### TASK-01.1: Prove the Vercel → Apps Script relay round trip and MailApp deliverability (SPIKE)
- **Type:** SPIKE · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W1 · **Size:** ≤ ½ day (time-boxed) · **Status:** Ready
- **Traces to:** ADR-01, ADR-03, ADR-04 (all `Proposed`), API-02, API-04, NFR-07, WI-01, EST R-01/R-02, Q-01
- **Depends on:** none · **Blocks:** TASK-01.2, TASK-01.5, TASK-01.6, TASK-01.7
- **INVEST:** ✓

**Question to answer:** Does a POST from a Vercel Preview function to an Apps Script web app (302 → `script.googleusercontent.com`) return the JSON body reliably with the shared secret in the body, with acceptable cold-start latency, and does a `MailApp` email from the owner's Gmail land in an external inbox (not spam)? Is the owner happy to approve ADR-01 Option 2, ADR-03 and ADR-04 on that evidence?
**Time-box:** ≤ ½ day.
**Output:** findings (latency, redirect behaviour, deliverability) and the owner's ADR decision recorded in SDD §6 (ADR status `Accepted` or a fallback chosen); TASK-01.3, 01.6, 02.1, 03.1 re-sized if needed. Throwaway code.

**Acceptance criteria**
- **AC-1** Given a test Apps Script deployment, when a Preview function POSTs a sample payload, then the measured round-trip time and the parsed JSON response are recorded on the issue.
- **AC-2** Given a MailApp test email to an external Gmail/Outlook address, when it arrives, then whether it landed in the inbox or spam is recorded.
- **AC-3** Given the evidence, when the owner reviews it, then ADR-01, ADR-03 and ADR-04 are marked `Accepted` (or a fallback is chosen and W2–W4 are flagged for re-planning).

#### TASK-01.2: Submissions Sheet exists with the agreed columns (DB)
- **Type:** DB · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W2 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-08, FR-09, AC-03.1, COMP-05, SDD §7.1, ADR-03, NFR-05, WI-09 (Sheet part)
- **Depends on:** TASK-01.1 · **Blocks:** TASK-01.3
- **INVEST:** ✓

**Change:** new `Submissions` tab in a private Google Sheet (production) and a separate test Sheet, header row in §7.1 order: `submissionId`, `submittedAt`, `name`, `email`, `phone`, `message`, `ownerNotification`, `autoReply`, `error`.
**Migration:** none (new store). Rollback: delete the Sheet. The `phone` column stays empty if STORY-09 is withdrawn.
**Constraints / indexes:** column order is the contract with COMP-04 (enforced by the relay, not the store).
**Data safety:** visitor PII; the Sheet is not shared beyond the owner's account (NFR-05).

**Acceptance criteria**
- **AC-1** Given the production and test Sheets, when opened, then each has a `Submissions` tab whose header row matches §7.1 exactly.
- **AC-2** Given the production Sheet's sharing settings, when inspected, then only the owner's account has access.
- **AC-3** Given sample rows in the test Sheet, when the owner uses filter, sort by `submittedAt` and File → Download → CSV, then all three work (FR-09).

#### TASK-01.3: Relay appends an accepted Submission as a Sheet row (BE)
- **Type:** BE · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-08, AC-03.1, COMP-04, COMP-05, API-02, SDD §7.1, §7.3 (formula injection), WI-06
- **Depends on:** TASK-01.2 · **Blocks:** TASK-01.4, TASK-02.1, TASK-03.1, TASK-04.3, TASK-07.2, TASK-10.2
- **INVEST:** ✓

**Interface:** API-02 `doPost(e)` in `integrations/apps-script/Code.gs`, COMP-02 → COMP-04.
**Behaviour:** parses `{secret, submission}`, appends one row in the fixed column order, escapes a leading `=`, `+`, `-`, `@` in `name`/`message`, returns `{ok, stored}`.
**Errors:** malformed body → `{ok:false, code:"BAD_REQUEST"}`; append failure → `{ok:false, code:"STORE_FAILED", stored:false}`.
**Auth / security:** secret check is TASK-04.3.
**Observability:** Apps Script execution log only; no PII in logs.

**Acceptance criteria**
- **AC-1** Given a valid relay payload, when `doPost` runs, then one row is appended with every field in §7.1 order and `{ok:true, stored:true}` is returned.
- **AC-2** Given a `message` starting with `=SUM(1)`, when it is stored, then the cell shows the literal text, not a formula result.
- **AC-3** Given a malformed body, when `doPost` runs, then `{ok:false, code:"BAD_REQUEST"}` is returned and no row is added.

#### TASK-01.4: Relay test deployment is live and wired to Preview (INFRA)
- **Type:** INFRA · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** COMP-04, API-02, SDD §9 (rollout step 2, env vars), §10 README, NFR-03, WI-09, WI-17 (relay env vars)
- **Depends on:** TASK-01.3 · **Blocks:** all E2E tasks, TASK-10.2, TASK-11.1
- **INVEST:** ✓

**Resource / config:** Apps Script bound to the **test** Sheet, deployed as web app (Execute as: Me; Anyone); Script Properties `CONTACT_RELAY_SECRET`, `OWNER_EMAIL`, `AUTO_REPLY_SENDER_NAME`, `RETENTION_MONTHS`; scopes authorised; failed-execution notifications on. Vercel Preview + `.env.local`: `CONTACT_RELAY_URL`, `CONTACT_RELAY_SECRET`. `integrations/apps-script/README.md` with setup and redeploy steps and the deployed version. (Production deployment is TASK-11.1.)
**Environments affected:** local, Preview.
**Rollback:** archive the test deployment; remove the env vars.
**Cost note:** INF-03, INF-05 ($0).

**Acceptance criteria**
- **AC-1** Given the Preview env, when the route handler runs, then it can read `CONTACT_RELAY_URL` and `CONTACT_RELAY_SECRET`, and neither appears in the client bundle or the repo.
- **AC-2** Given the README, when a second person follows it, then they can redeploy a new `Code.gs` version to the test deployment without other help.
- **AC-3** Given the Apps Script project, when inspected, then the secret and owner email are Script Properties, not literals in `Code.gs`.

#### TASK-01.5: Contact route accepts, validates and logs a submission (BE)
- **Type:** BE · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W2 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-13, FR-15, COMP-02, COMP-03, API-01, SDD §7.3 (size guard), §8 Observability, NFR-03, ADR-01, WI-03
- **Depends on:** TASK-01.1, ENB-02 · **Blocks:** TASK-01.6, TASK-04.2, TASK-05.2, TASK-08.3
- **INVEST:** ✓

**Interface:** API-01 `POST /api/contact` (Node.js runtime), COMP-01 → COMP-02.
**Behaviour:** size guard, JSON parse, server-side COMP-03 validation, server-set `submittedAt`; relay call stubbed until TASK-01.6.
**Errors:** > 16 KB → `413 TOO_LARGE`; malformed JSON → `400 BAD_REQUEST`; field errors → `400 VALIDATION` + `fields`; unexpected → `500 INTERNAL`.
**Auth / security:** public; server-side validation is authoritative.
**Observability:** one structured log line per request (`event`, `outcome`, `submissionId`), no PII.

**Acceptance criteria**
- **AC-1** Given a body with an invalid email and empty message, when posted, then the response is `400` with `code:"VALIDATION"` and `fields.email` and `fields.message`.
- **AC-2** Given a body larger than 16 KB, when posted, then the response is `413 TOO_LARGE` before the JSON is parsed.
- **AC-3** Given any request, when it completes, then exactly one log line with `outcome` and `submissionId` and no name, email or message is written.

#### TASK-01.6: Route forwards accepted submissions to the relay and reports the outcome (BE)
- **Type:** BE · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-03, FR-08, NFR-06, COMP-02, API-02, FLOW-01 error paths, SDD A-08, WI-05
- **Depends on:** TASK-01.5, TASK-01.1 (contract-first against an API-02 stub) · **Blocks:** TASK-01.8, TASK-09.1
- **INVEST:** ✓ (dense for ½ day; split happy/error path if the spike shows extra work)

**Interface:** API-02 client in COMP-02.
**Behaviour:** POST `{secret, submission}` to `CONTACT_RELAY_URL` with a 10 s timeout; `ok && stored` → `200 {ok:true}` (including partial success where an email failed).
**Errors:** timeout, unreachable, `ok:false` or `stored:false` → `502 UPSTREAM`.
**Auth / security:** secret read from server env only.
**Observability:** `outcome:"accepted"` or `"upstream_error"`.

**Acceptance criteria**
- **AC-1** Given the relay returns `{ok:true, stored:true}`, when the route finishes, then it responds `200 {ok:true}`.
- **AC-2** Given the relay returns `stored:false`, or doesn't answer within 10 s, when the route finishes, then it responds `502` with `code:"UPSTREAM"`.
- **AC-3** Given the relay returns `stored:true` with `autoReply:"failed"`, when the route finishes, then it still responds `200` (partial success, SDD A-08).

#### TASK-01.7: Contact form sends to the new endpoint instead of Web3Forms (FE)
- **Type:** FE · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W2 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-10, NFR-03, COMP-01, API-01, SDD §7.2 (idle → sending → success), ADR-01, WI-10 (part)
- **Depends on:** TASK-01.1, TASK-04.1 · **Blocks:** TASK-05.4, TASK-06.2, TASK-07.1, TASK-08.2
- **INVEST:** ✓

**Screen / component:** Contact section, `app/components/Contact.jsx` (COMP-01).
**User-visible behaviour:** the form submits as before; on success the form clears.
**States to cover:** idle, sending, success (styling of messages is TASK-06.1/06.2).
**Accessibility:** unchanged here (TASK-08.1).
**Responsive / theme:** unchanged.
**Contract used:** API-01 (mock until TASK-01.5/01.6 are on Preview); payload includes `submissionId` (one per form fill), `website` (honeypot) and `turnstileToken` (from TASK-05.4).

**Acceptance criteria**
- **AC-1** Given a valid form, when the visitor submits, then a JSON POST goes to `/api/contact` with name, email, message, `website` and a UUID `submissionId`, and no request goes to `api.web3forms.com`.
- **AC-2** Given API-01 responds `200`, when the response arrives, then the form fields are cleared and the status becomes success.
- **AC-3** Given the repository source, when searched, then no `access_key` literal remains (NFR-03).

#### TASK-01.8: Verify a genuine enquiry is stored end to end (E2E)
- **Type:** E2E · **Parent:** STORY-01
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-03.1, AC-03.2, AC-03.3, FLOW-01, WI-19 (part)
- **Depends on:** TASK-01.4, TASK-01.6, TASK-01.7, TASK-05.5 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** AC-03.1 (row with all fields and server timestamp), AC-03.2 (row survives deleting the owner email), AC-03.3 (sort/filter/CSV).
**Preconditions / test data:** test relay on the latest `Code.gs`; Preview using Turnstile always-pass test keys (A-07); test Sheet.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first (manual script written that way so it can become Playwright later, Q-07).

**Acceptance criteria**
- **AC-1** Given a submission on Preview, when it succeeds, then the test Sheet has a row whose `submittedAt` is server time (UTC) and whose fields match the input; evidence attached to the issue.
- **AC-2** Given that row, when the owner email is deleted, then the row is still in the Sheet.
- **AC-3** Given the scripted run, when complete, then each step is tagged with STORY-01 and its AC ID and the results are recorded.

---

### STORY-02: The owner is emailed about every saved Submission
- **Type:** Story · **Priority:** Must · **Wave:** W4–W5 · **Size:** 2 tasks · **Status:** Ready
- **Traces to:** US-03, FR-07, NFR-06, COMP-04, API-04, ADR-04, WI-07, WI-19
- **Depends on:** STORY-01 (TASK-01.3) · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As the site owner, I want an email for every genuine enquiry so that I can respond without checking the Sheet.
**Demonstrable outcome:** a Preview submission arrives in the owner's inbox; replying to it addresses the visitor; a forced email failure shows `failed` in the Sheet.
**Tasks:** TASK-02.1 (BE), TASK-02.2 (E2E)

**Acceptance criteria**
- **AC-1** *(derived, FR-07)* Given an accepted submission, when it is stored, then the owner receives "New portfolio enquiry from <name>" with name, email, timestamp and the full message.
- **AC-2** *(derived, API-04)* Given the owner notification, when the owner clicks reply, then the reply is addressed to the visitor's email.
- **AC-3** *(derived, NFR-06)* Given the owner email fails to send, when processing ends, then the row is still stored with `ownerNotification = failed` and an `error` value.

#### TASK-02.1: Relay emails the owner after storing the row (BE)
- **Type:** BE · **Parent:** STORY-02
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-07, FR-15, NFR-06, COMP-04, API-04, ADR-04, WI-07 (part)
- **Depends on:** TASK-01.3 · **Blocks:** TASK-02.2, TASK-09.1
- **INVEST:** ✓

**Interface:** API-04 owner notification inside COMP-04.
**Behaviour:** after a successful append only: send the owner notification (`to: OWNER_EMAIL`, `replyTo` visitor, plain text); write `ownerNotification` = `sent`/`failed` and `error`.
**Errors:** send failure → `failed` recorded; the relay still returns `ok:true, stored:true`.
**Auth / security:** plain text only; no HTML rendering of user input.
**Observability:** outcome column on the row.

**Acceptance criteria**
- **AC-1** Given an appended row, when the relay runs, then one owner email with name, email, timestamp and full message is sent and `ownerNotification = sent`.
- **AC-2** Given the append failed, when the relay runs, then no owner email is sent.
- **AC-3** Given `MailApp` throws, when the relay runs, then the row has `ownerNotification = failed` and an `error` value, and the response is still `stored:true`.

#### TASK-02.2: Verify owner notification end to end (E2E)
- **Type:** E2E · **Parent:** STORY-02
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-07, NFR-06, FLOW-01, WI-19 (part)
- **Depends on:** TASK-02.1, TASK-01.4, TASK-01.6, TASK-01.7, TASK-05.5 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** STORY-02 AC-1 (content), AC-2 (reply-to), AC-3 (forced failure, e.g. an invalid `OWNER_EMAIL` on the test deployment).
**Preconditions / test data:** test relay on the latest `Code.gs`; owner test inbox.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a Preview submission, when it succeeds, then the owner test inbox receives the notification with all fields; evidence attached.
- **AC-2** Given the forced-failure configuration, when a submission is made, then the visitor sees success and the row shows `ownerNotification = failed`.
- **AC-3** Given the run, when complete, then each step is tagged with STORY-02 and its AC ID.

---

### STORY-03: The visitor receives an auto-reply
- **Type:** Story · **Priority:** Must · **Wave:** W4–W6 · **Size:** 3 tasks · **Status:** Ready (wording assumed, A-08 / Q-06)
- **Traces to:** US-02, FR-05, FR-06, FR-15, AC-02.1, AC-02.2, AC-02.3, NFR-07, COMP-04, API-04, ADR-04, BRD R-02, SDD §7.3 (rate limit), WI-07, WI-19
- **Depends on:** STORY-01 · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As a visitor who sent a message, I want an automatic confirmation email so that I know my message arrived and when to expect a reply.
**Demonstrable outcome:** submit on Preview with an external address and show the auto-reply promising a reply within 2 business days; reply to it and show it reaches the owner.
**Tasks:** TASK-03.1 (BE), TASK-03.2 (BE), TASK-03.3 (E2E)

**Acceptance criteria**
- **AC-02.1** Given a valid submission with email `x@example.com`, when it is accepted, then an email is delivered to `x@example.com` within a few minutes thanking them and stating a response within 2 business days.
- **AC-02.2** Given the auto-reply, when the visitor replies to it, then the reply reaches the owner's address.
- **AC-02.3** Given a submission that is rejected (spam or error), when processing ends, then no auto-reply is sent.

#### TASK-03.1: Relay sends the auto-reply after the row is stored (BE)
- **Type:** BE · **Parent:** STORY-03
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready (wording per A-08; swap when Q-06 is answered)
- **Traces to:** FR-05, FR-06, FR-15, AC-02.1, AC-02.2, NFR-07, COMP-04, API-04, ADR-04, WI-07 (part)
- **Depends on:** TASK-01.3 · **Blocks:** TASK-03.2
- **INVEST:** ✓

**Interface:** API-04 auto-reply inside COMP-04.
**Behaviour:** after a successful append: send to the visitor with sender name `AUTO_REPLY_SENDER_NAME`, `replyTo: OWNER_EMAIL`, subject "Thanks for getting in touch", plain text thanking them by name, "within 2 business days", a copy of the message truncated to 500 chars, and the owner's email; write `autoReply` = `sent`/`failed`.
**Errors:** send failure → `failed` + `error`; still `stored:true`.
**Auth / security:** plain text; fixed template (BRD R-02).
**Observability:** outcome column.

**Acceptance criteria**
- **AC-1** Given an appended row, when the relay runs, then the visitor gets one plain-text email containing their name, "within 2 business days" and at most 500 characters of their message, and `autoReply = sent`.
- **AC-2** Given the auto-reply, when inspected, then its reply-to is `OWNER_EMAIL` and its sender name is `AUTO_REPLY_SENDER_NAME`.
- **AC-3** Given the append failed, when the relay runs, then no auto-reply is sent.

#### TASK-03.2: Auto-reply is skipped for bad addresses and rate-limited per recipient (BE)
- **Type:** BE · **Parent:** STORY-03
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-15, AC-02.3, BRD R-02, SDD §7.3 (re-check, rate limit), SDD A-09, WI-07 (part)
- **Depends on:** TASK-03.1 · **Blocks:** TASK-03.3
- **INVEST:** ✓

**Interface:** COMP-04 auto-reply step.
**Behaviour:** re-check the email pattern server-side before sending; at most one auto-reply per lower-cased address per hour (`ar:<email>`, 1 h TTL). The row is still stored and the owner still notified.
**Errors:** pattern fails → `autoReply = skipped`; rate-limited → `autoReply = skipped`, `error = "rate-limited"`.
**Auth / security:** limits auto-reply abuse (R-02).
**Observability:** outcome columns.

**Acceptance criteria**
- **AC-1** Given two accepted submissions from the same address within an hour, when both are processed, then only the first gets an auto-reply and the second row shows `autoReply = skipped`, `error = rate-limited`.
- **AC-2** Given a stored submission whose email fails the relay's re-check, when processed, then no auto-reply is sent and `autoReply = skipped`.
- **AC-3** Given either skip case, when processed, then the owner notification is still sent.

#### TASK-03.3: Verify the auto-reply end to end (E2E)
- **Type:** E2E · **Parent:** STORY-03
- **Priority:** Must · **Wave:** W6 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-02.1, AC-02.2, AC-02.3, NFR-07, FLOW-01, FLOW-02, WI-19 (part)
- **Depends on:** TASK-03.2, TASK-01.4, TASK-05.6 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** AC-02.1 (delivered to an external inbox, not spam, within minutes), AC-02.2 (visitor reply reaches the owner), AC-02.3 (rejected token and honeypot hit → no auto-reply), rate limit.
**Preconditions / test data:** two external mailboxes (Gmail and one non-Gmail); test relay on latest `Code.gs`.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a Preview submission from an external address, when 5 minutes have passed, then the auto-reply is in the inbox (not spam) of both test providers; evidence attached.
- **AC-2** Given the visitor replies to the auto-reply, when the owner checks their inbox, then the reply is there.
- **AC-3** Given a submission rejected by the bot check, when 5 minutes have passed, then no auto-reply has arrived.

---

### STORY-04: Honeypot-filled submissions are silently dropped
- **Type:** Story · **Priority:** Must · **Wave:** W1–W5 · **Size:** 4 tasks · **Status:** Ready (silent drop per A-09 / Q-12)
- **Traces to:** US-01, FR-01, FR-03, AC-01.1, COMP-01, COMP-02, COMP-04, API-01, API-02, FLOW-02, SDD §7.3, SDD R-06, WI-13, WI-03, WI-06, WI-19
- **Depends on:** STORY-01 (route and relay) · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As the site owner, I want obvious bot submissions dropped before anything is stored or sent so that only genuine enquiries reach me.
**Demonstrable outcome:** a request with the hidden `website` field filled gets a normal-looking success but produces no row, owner email or auto-reply; a direct relay call without the secret does nothing.
**Tasks:** TASK-04.1 (FE), TASK-04.2 (BE), TASK-04.3 (BE), TASK-04.4 (E2E)

**Acceptance criteria**
- **AC-01.1** (honeypot part) Given a submission whose honeypot field is filled, when it is sent, then no owner email, stored record or auto-reply is produced.
- **AC-2** *(derived, FR-03, SDD §7.3)* Given a call made straight to the relay without the shared secret, when it is received, then nothing is stored or sent.
- **AC-3** *(derived, SDD R-06)* Given a genuine visitor using browser autofill, when they submit, then the honeypot stays empty and the submission succeeds.

#### TASK-04.1: Form includes a hidden honeypot field (FE)
- **Type:** FE · **Parent:** STORY-04
- **Priority:** Must · **Wave:** W1 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-01, AC-01.1, COMP-01, ADR-02, SDD §7.6, WI-13
- **Depends on:** none · **Blocks:** TASK-01.7, TASK-04.4
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01).
**User-visible behaviour:** nothing visible; a `website` input sits off-screen.
**States to cover:** n/a.
**Accessibility:** hidden from assistive tech and skipped by keyboard.
**Responsive / theme:** off-screen at every breakpoint.
**Contract used:** `website` field in API-01 (sent by TASK-01.7).

**Acceptance criteria**
- **AC-1** Given the Contact section, when viewed at mobile and desktop widths, then no honeypot field is visible.
- **AC-2** Given keyboard-only navigation, when tabbing through the form, then focus never lands on the honeypot.
- **AC-3** Given a screen reader, when reading the form, then the honeypot is not announced.

#### TASK-04.2: Route silently drops honeypot hits (BE)
- **Type:** BE · **Parent:** STORY-04
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-01, FR-03, AC-01.1, COMP-02, API-01, FLOW-02, SDD §7.3, A-09, WI-03 (part)
- **Depends on:** TASK-01.5 · **Blocks:** TASK-04.4
- **INVEST:** ✓

**Interface:** API-01.
**Behaviour:** non-empty `website` → stop before Turnstile and relay calls.
**Errors:** responds `200 {ok:true}` (silent drop).
**Auth / security:** no downstream call of any kind.
**Observability:** `outcome:"rejected:honeypot"`.

**Acceptance criteria**
- **AC-1** Given a request with `website` filled, when posted, then the response is `200 {ok:true}`.
- **AC-2** Given that request, when processed, then neither siteverify nor the relay is called.
- **AC-3** Given that request, when processed, then a log line with `outcome:"rejected:honeypot"` and no PII is written.

#### TASK-04.3: Relay ignores calls without the shared secret (BE)
- **Type:** BE · **Parent:** STORY-04
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-03, NFR-03, COMP-04, API-02, SDD §7.3, WI-06 (part)
- **Depends on:** TASK-01.3 · **Blocks:** TASK-04.4, TASK-11.1
- **INVEST:** ✓

**Interface:** API-02 `doPost`.
**Behaviour:** compare the body `secret` with Script Property `CONTACT_RELAY_SECRET` before anything else.
**Errors:** missing or wrong secret → `{ok:false, code:"UNAUTHORIZED"}`, nothing stored or sent.
**Auth / security:** the secret is never logged.
**Observability:** Apps Script execution log notes the rejection without the payload.

**Acceptance criteria**
- **AC-1** Given a relay call without `secret`, when received, then `{ok:false, code:"UNAUTHORIZED"}` is returned and no row is added.
- **AC-2** Given a relay call with a wrong secret, when received, then no email is sent.
- **AC-3** Given the correct secret, when received, then processing continues as in TASK-01.3.

#### TASK-04.4: Verify honeypot and relay-secret rejections (E2E)
- **Type:** E2E · **Parent:** STORY-04
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-01.1, FR-03, FLOW-02, SDD R-06, WI-19 (part)
- **Depends on:** TASK-04.1, TASK-04.2, TASK-04.3, TASK-01.4 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** honeypot-filled POST to `/api/contact`; direct POST to the relay URL without the secret; genuine submission with browser autofill in Chrome, Safari and Firefox.
**Preconditions / test data:** test relay; test Sheet; HTTP client for direct requests.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a honeypot-filled request, when sent, then the response is 200 and the Sheet, owner inbox and test visitor inbox are unchanged.
- **AC-2** Given a direct relay call without the secret, when sent, then nothing is stored or emailed.
- **AC-3** Given autofill in three browsers, when a genuine visitor submits, then each submission is stored.

---

### STORY-05: Submissions without a valid bot-check token are rejected, without puzzling genuine visitors
- **Type:** Story · **Priority:** Must · **Wave:** W1–W5 · **Size:** 6 tasks · **Status:** Ready (after TASK-05.1)
- **Traces to:** US-01, FR-01, FR-02, FR-03, FR-04, AC-01.1, AC-01.2, AC-01.3, NFR-02, NFR-04, NFR-08, NFR-09, COMP-01, COMP-02, API-03, FLOW-02, FLOW-03, ADR-02, WI-04, WI-12, WI-17, WI-18, WI-19
- **Depends on:** ENB-01, STORY-01 (route) · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As the site owner, I want automated submissions blocked by a server-verified bot check so that only genuine enquiries reach me, without annoying real visitors.
**Demonstrable outcome:** normal submission succeeds with no puzzle; a request with no or a bad token gets 403 and produces nothing; when Turnstile is down nothing is stored.
**Tasks:** TASK-05.1 (SPIKE), TASK-05.2 (BE), TASK-05.3 (BE), TASK-05.4 (FE), TASK-05.5 (FE), TASK-05.6 (E2E)

**Acceptance criteria**
- **AC-01.1** (bot-check part) Given a submission that fails the bot check, when it is sent, then no owner email, stored record or auto-reply is produced.
- **AC-01.2** Given a genuine visitor on a normal browser, when they complete and submit the form, then it succeeds without a visible puzzle in the typical case.
- **AC-01.3** Given a request posted directly to the submission endpoint without a valid bot-check token, when it is received, then it is rejected server-side.
- **AC-4** *(derived, FR-02 / FLOW-03)* Given Turnstile can't pass a visitor silently, when the widget shows its checkbox, then the visitor can complete it and submit; if they submit before it's done, they're asked to complete the verification.

#### TASK-05.1: Confirm the Turnstile lifecycle and Preview hostname approach (SPIKE)
- **Type:** SPIKE · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W1 · **Size:** ≤ ½ day (time-boxed) · **Status:** Ready
- **Traces to:** ADR-02 (`Proposed`), API-03, FLOW-03, NFR-02, EST R-03, EST R-11, Q-01, Q-08 (EST Q-09), WI-04, WI-12 (Low confidence). **Not in EST-PORT-27** — added because ADR-02 is `Proposed` and the Preview-hostname design gap is open.
- **Depends on:** none · **Blocks:** ENB-01
- **INVEST:** ✓

**Question to answer:** Does explicit `turnstile.render` + reset-after-attempt work in this React 19 client component with `next/script` `lazyOnload`, and should Vercel Preview use Cloudflare test keys or a Preview hostname on the widget (Q-08)? Is the owner happy to approve ADR-02?
**Time-box:** ≤ ½ day.
**Output:** decision recorded in SDD ADR-02 and as the Q-08 answer; ENB-01, TASK-05.2–05.5 re-sized if needed.

**Acceptance criteria**
- **AC-1** Given a throwaway page using Cloudflare's test site keys, when the widget renders, resets and expires, then the observed behaviour (and any React lifecycle issue) is recorded.
- **AC-2** Given the Preview-hostname options, when compared, then one is chosen and recorded as the answer to Q-08.
- **AC-3** Given the evidence, when the owner reviews it, then ADR-02 is `Accepted` or an alternative chosen and STORY-05 tasks updated.

#### TASK-05.2: Route rejects requests without a valid Turnstile token (BE)
- **Type:** BE · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-01, FR-03, FR-04, AC-01.1, AC-01.3, COMP-02, API-03, FLOW-02, SDD §7.3, WI-04 (part)
- **Depends on:** TASK-01.5, ENB-01 · **Blocks:** TASK-05.3
- **INVEST:** ✓

**Interface:** API-03 siteverify, called from API-01.
**Behaviour:** after validation and honeypot, verify `turnstileToken` with `TURNSTILE_SECRET_KEY` and `idempotency_key=submissionId`; require `success === true`.
**Errors:** missing, invalid or expired token → `403 BOT_CHECK_FAILED`; relay not called.
**Auth / security:** secret key server-only.
**Observability:** `outcome:"rejected:turnstile"` with Turnstile error codes, no PII.

**Acceptance criteria**
- **AC-1** Given a request without `turnstileToken`, when posted, then the response is `403 BOT_CHECK_FAILED` and the relay is not called.
- **AC-2** Given a token rejected by siteverify (test "always fail" secret), when posted, then the response is `403` and nothing is stored or sent.
- **AC-3** Given a token accepted by siteverify, when posted, then processing continues to the relay.

#### TASK-05.3: Bot check fails closed and only trusts allowed hostnames (BE)
- **Type:** BE · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-04, AC-01.3, COMP-02, API-03, SDD §7.3, §9 `ALLOWED_HOSTNAMES`, WI-04 (part)
- **Depends on:** TASK-05.2 · **Blocks:** TASK-05.6
- **INVEST:** ✓

**Interface:** API-03.
**Behaviour:** siteverify `hostname` must be in `ALLOWED_HOSTNAMES`.
**Errors:** hostname not allowed → `403 BOT_CHECK_FAILED`; siteverify unreachable or non-200 → `503 VERIFY_UNAVAILABLE`; relay not called in either case.
**Auth / security:** fail closed.
**Observability:** distinct log outcomes for hostname mismatch and verify-unavailable.

**Acceptance criteria**
- **AC-1** Given siteverify returns success for a hostname not in `ALLOWED_HOSTNAMES`, when posted, then the response is `403` and nothing is stored.
- **AC-2** Given siteverify is unreachable or returns non-200, when posted, then the response is `503 VERIFY_UNAVAILABLE` and the relay is not called.

#### TASK-05.4: Turnstile widget appears in the form in the current theme (FE)
- **Type:** FE · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-01, FR-02, NFR-02, NFR-08, NFR-09, COMP-01, ADR-02, SDD §7.6, WI-12 (part)
- **Depends on:** TASK-01.7, ENB-01 · **Blocks:** TASK-05.5
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01), container above the submit button.
**User-visible behaviour:** in the typical case the widget passes silently; the token is sent as `turnstileToken`.
**States to cover:** loading (widget spinner), success, error (widget error).
**Accessibility:** widget is keyboard operable (Cloudflare WCAG 2.1 AA).
**Responsive / theme:** light/dark theme follows the existing `isDarkMode` prop.
**Contract used:** API-01 `turnstileToken`.

**Acceptance criteria**
- **AC-1** Given the page loads, when the Contact section mounts, then the Turnstile script loads lazily (not blocking first render) and the widget renders.
- **AC-2** Given dark mode is on, when the widget renders, then it uses the dark theme (and light when off).
- **AC-3** Given the widget issues a token, when the visitor submits, then the token is sent as `turnstileToken` in the API-01 request.

#### TASK-05.5: Widget resets after each attempt and asks for verification when needed (FE)
- **Type:** FE · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-02, FLOW-03, COMP-01, ADR-02 consequences (single-use, 300 s tokens), WI-12 (part)
- **Depends on:** TASK-05.4 · **Blocks:** TASK-05.6, TASK-01.8, TASK-02.2, TASK-06.4
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01).
**User-visible behaviour:** after any attempt (success or error) the widget resets for a fresh token; if the visitor submits without a token, "Please complete the verification above" appears next to the widget and API-01 isn't called; an expired or errored widget asks them to retry.
**States to cover:** no token, expired, error, reset.
**Accessibility:** the prompt is announced via the status region.
**Responsive / theme:** as TASK-05.4.
**Contract used:** API-01; `403 BOT_CHECK_FAILED` message "We couldn't verify you're human. Please try again."

**Acceptance criteria**
- **AC-1** Given no token yet, when the visitor submits, then no request is sent and "Please complete the verification above" is shown and announced.
- **AC-2** Given a failed or successful attempt, when it completes, then the widget is reset and a retry sends a new token.
- **AC-3** Given API-01 returns `403 BOT_CHECK_FAILED`, when shown, then the visitor sees the "couldn't verify you're human" message and their input is kept.

#### TASK-05.6: Verify the bot check end to end (E2E)
- **Type:** E2E · **Parent:** STORY-05
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-01.1, AC-01.2, AC-01.3, FR-02, NFR-04 (widget operability), FLOW-02, FLOW-03, WI-19 (part), WI-18 (part)
- **Depends on:** TASK-05.3, TASK-05.5, TASK-01.4 · **Blocks:** TASK-03.3, TASK-11.1
- **INVEST:** ✓

**Scenarios:** AC-01.2 (genuine submit, no puzzle), AC-01.3 (direct POST without token → 403), AC-01.1 (always-fail key → nothing stored/sent), FLOW-03 (forced interactive challenge via Cloudflare's "force interactive" test key), 503 path, keyboard operation of the widget.
**Preconditions / test data:** Cloudflare test keys (always pass, always fail, force interactive); test relay.
**Environments:** Vercel Preview; local for the 503 path if it can't be simulated on Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given the always-pass key, when a genuine submission is made, then it succeeds with no visible puzzle.
- **AC-2** Given a direct POST without a token and a POST with the always-fail key, when sent, then both get 403 and the Sheet and inboxes are unchanged.
- **AC-3** Given the force-interactive key, when the visitor completes the checkbox with the keyboard only, then the submission succeeds.

---

### STORY-06: The visitor knows whether their message was sent
- **Type:** Story · **Priority:** Must · **Wave:** W1–W5 · **Size:** 4 tasks · **Status:** Ready
- **Traces to:** US-04, FR-10, FR-11, AC-04.1, AC-04.2, AC-04.5, NFR-04, NFR-09, COMP-01, API-01 errors, SDD §7.2, §7.6, WI-10, WI-14, WI-18, WI-19
- **Depends on:** STORY-01 (TASK-01.7) · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As a visitor, I want clear success or error feedback so that I know whether to wait for a reply or try again.
**Demonstrable outcome:** success shows a green panel and clears the form; with the network off, a red panel appears with a mailto link and the input is kept; both are announced by a screen reader.
**Tasks:** TASK-06.1 (FE), TASK-06.2 (FE), TASK-06.3 (E2E), TASK-06.4 (E2E)

**Acceptance criteria**
- **AC-04.1** Given a valid submission, when sending succeeds, then a styled success message is shown and the form is cleared.
- **AC-04.2** Given the network is unavailable, when the visitor submits, then a styled error message is shown (not stuck on "Sending…"), the entered data is kept, and the owner's email is offered as a fallback.
- **AC-04.5** Given success/error messages, when read by a screen reader, then they are announced (via an `aria-live` region).

#### TASK-06.1: Status messages appear in styled, announced panels (FE)
- **Type:** FE · **Parent:** STORY-06
- **Priority:** Must · **Wave:** W1 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-10, FR-11, AC-04.1, AC-04.5, NFR-04, NFR-09, COMP-01, SDD §7.6, WI-14
- **Depends on:** none · **Blocks:** TASK-06.2, TASK-10.1
- **INVEST:** ✓

**Screen / component:** Contact form status area (COMP-01), replacing the plain `<p>{result}</p>`.
**User-visible behaviour:** success in a green-tinted panel, errors in a red-tinted panel, each with text (not colour alone).
**States to cover:** idle (empty), success, error.
**Accessibility:** `role="status"`, `aria-live="polite"`.
**Responsive / theme:** light and dark variants on the existing theme tokens.
**Contract used:** none (driven by form status).

**Acceptance criteria**
- **AC-1** Given status success, when shown, then a green-tinted panel with the success text appears, readable in light and dark mode.
- **AC-2** Given status error, when shown, then a red-tinted panel with the error text appears, readable in light and dark mode.
- **AC-3** Given a screen reader, when the panel text changes, then the new text is announced.

#### TASK-06.2: Failed submissions show a helpful error and keep the visitor's input (FE)
- **Type:** FE · **Parent:** STORY-06
- **Priority:** Must · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-11, AC-04.2, COMP-01, API-01 error table, SDD §7.2 (15 s timeout, sending → error), WI-10 (part)
- **Depends on:** TASK-01.7, TASK-06.1 · **Blocks:** TASK-06.3, TASK-06.4, TASK-07.3
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01).
**User-visible behaviour:** network failure or 15 s timeout → "Couldn't reach the server. Check your connection and try again, or email me directly." with a `mailto:` link; `413` → "Your message is too long."; `400 BAD_REQUEST`, `502`, `503`, `500` → generic error with retry and mailto. Input kept on every error.
**States to cover:** error (each case), retry.
**Accessibility:** announced via the status region.
**Responsive / theme:** as TASK-06.1.
**Contract used:** API-01 errors (mock until the route is on Preview).

**Acceptance criteria**
- **AC-1** Given the network is offline, when the visitor submits, then within 15 s the error panel shows the connection message with a `mailto:` link to the owner and the form is no longer "Sending…".
- **AC-2** Given API-01 returns 502, 503 or 500, when the response arrives, then the generic error with retry and mailto is shown.
- **AC-3** Given any error, when it is shown, then every field still contains what the visitor typed.

#### TASK-06.3: Verify success and error feedback end to end (E2E)
- **Type:** E2E · **Parent:** STORY-06
- **Priority:** Must · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-04.1, AC-04.2, API-01 errors (400/413/502/503), WI-19 (part)
- **Depends on:** TASK-06.2, TASK-01.4 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** AC-04.1 success; AC-04.2 offline (DevTools); 413 (oversized message); 502 (test relay URL pointed at an invalid deployment); 503 (where it can be simulated).
**Preconditions / test data:** test relay; ability to change Preview env vars for the 502 case.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a successful submission, when complete, then the green panel shows and the form is empty; screenshot attached.
- **AC-2** Given the browser is offline, when the visitor submits, then the red panel with mailto shows and the input is kept; screenshot attached.
- **AC-3** Given the relay is unreachable, when the visitor submits, then the generic error shows and no row is added.

#### TASK-06.4: Verify feedback accessibility in both themes (E2E)
- **Type:** E2E · **Parent:** STORY-06
- **Priority:** Should · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-04.5, NFR-04, NFR-09, SDD §8 Accessibility, WI-18
- **Depends on:** TASK-06.2, TASK-05.5, TASK-08.3 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** keyboard-only pass through the whole form; screen-reader announcement of success, error and verification prompts (VoiceOver); contrast of both panels and field errors in light and dark themes.
**Preconditions / test data:** Preview; VoiceOver; a contrast checker.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given keyboard only, when filling and submitting the form, then every control is reachable and operable in a logical order.
- **AC-2** Given VoiceOver, when success and error states occur, then each message is announced.
- **AC-3** Given light and dark themes, when checked, then success, error and field-error text meet WCAG 2.1 AA contrast (4.5:1).

---

### STORY-07: A visitor can't send the same message twice by accident
- **Type:** Story · **Priority:** Should · **Wave:** W3–W5 · **Size:** 3 tasks · **Status:** Ready
- **Traces to:** US-04, FR-12, AC-04.3, COMP-01, COMP-04, SDD §7.1 `submissionId`, §7.3 (dedupe), WI-10, WI-06, WI-19
- **Depends on:** STORY-01 · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As a visitor, I want the form to stop me sending duplicates so that I don't spam the owner by accident.
**Demonstrable outcome:** double-clicking submit or retrying after a timeout results in one row and one auto-reply.
**Tasks:** TASK-07.1 (FE), TASK-07.2 (BE), TASK-07.3 (E2E)

**Acceptance criteria**
- **AC-04.3** Given a submission is in progress, when the visitor clicks submit again, then no duplicate submission is sent.
- **AC-2** *(derived, SDD §7.3)* Given a retry after an error reuses the same `submissionId`, when the relay already processed it, then no second row or email is created and the visitor sees success.

#### TASK-07.1: Submit button is disabled while sending (FE)
- **Type:** FE · **Parent:** STORY-07
- **Priority:** Should · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-12, AC-04.3, COMP-01, SDD §7.2, §7.6, WI-10 (part)
- **Depends on:** TASK-01.7 · **Blocks:** TASK-07.3
- **INVEST:** ✓

**Screen / component:** submit button (COMP-01).
**User-visible behaviour:** label "Sending…", reduced opacity, not clickable while sending; re-enabled on success or error. `submissionId` is reused on retry and renewed after success.
**States to cover:** sending, disabled.
**Accessibility:** `disabled` and `aria-busy` while sending.
**Responsive / theme:** both themes.
**Contract used:** API-01.

**Acceptance criteria**
- **AC-1** Given a submission in progress, when the visitor clicks submit again, then no second request is sent.
- **AC-2** Given the sending state, when inspected, then the button is `disabled`, has `aria-busy="true"` and reads "Sending…".
- **AC-3** Given an error, when the visitor retries, then the request carries the same `submissionId`; after a success, the next fill gets a new one.

#### TASK-07.2: Relay processes each submissionId once (BE)
- **Type:** BE · **Parent:** STORY-07
- **Priority:** Should · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-12, AC-04.3, NFR-06, COMP-04, API-02, SDD §7.3, WI-06 (part)
- **Depends on:** TASK-01.3 · **Blocks:** TASK-07.3
- **INVEST:** ✓

**Interface:** API-02 `doPost`.
**Behaviour:** under a 10 s script lock, a `submissionId` seen in the last 10 minutes is treated as already processed.
**Errors:** repeat → `{ok:true, stored:true, duplicate:true}` with no new row or email; lock timeout → `ok:false` (route returns 502, visitor retries with the same id).
**Auth / security:** after the secret check.
**Observability:** `duplicate` flag in the response.

**Acceptance criteria**
- **AC-1** Given the same payload sent twice within 10 minutes, when processed, then one row and one set of emails exist and the second response has `duplicate:true`.
- **AC-2** Given two different submissions sent at the same moment, when processed, then both rows are stored intact (no interleaving).

#### TASK-07.3: Verify duplicates are prevented end to end (E2E)
- **Type:** E2E · **Parent:** STORY-07
- **Priority:** Should · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-04.3, STORY-07 AC-2, WI-19 (retry dedupe)
- **Depends on:** TASK-07.1, TASK-07.2, TASK-06.2, TASK-01.4 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** rapid double click; retry after a forced timeout where the first request actually reached the relay.
**Preconditions / test data:** DevTools network throttling; test relay.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a double click on submit, when processing ends, then the Sheet has one new row and the visitor one auto-reply.
- **AC-2** Given a retry after a client timeout, when the retry succeeds, then the Sheet still has one row for that `submissionId`.

---

### STORY-08: The visitor is told which field to fix
- **Type:** Story · **Priority:** Should · **Wave:** W1–W5 · **Size:** 4 tasks · **Status:** Ready
- **Traces to:** US-04, FR-13, AC-04.4, NFR-04, COMP-01, COMP-03, API-01 `VALIDATION`, SDD §7.3, §7.6, WI-11, WI-18, WI-19
- **Depends on:** ENB-02, STORY-01 (TASK-01.7) · **Blocks:** STORY-11
- **INVEST:** ✓

**User story:** As a visitor, I want to be told which field is wrong so that I can fix it and send my message.
**Demonstrable outcome:** submitting with an empty name and a bad email shows messages under each field and moves focus to the first one; the same happens when the server finds a problem.
**Tasks:** TASK-08.1 (FE), TASK-08.2 (FE), TASK-08.3 (FE), TASK-08.4 (E2E)

**Acceptance criteria**
- **AC-04.4** Given an invalid email or empty required field, when the visitor submits, then a message identifies the field to fix.
- **AC-2** *(derived, SDD §7.3)* Given the server rejects a field the browser accepted, when the response arrives, then the field's message is shown in the same place and focus moves to it.

#### TASK-08.1: Form fields have accessible labels and error slots (FE)
- **Type:** FE · **Parent:** STORY-08
- **Priority:** Should · **Wave:** W1 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** NFR-04, FR-13, COMP-01, SDD §7.6, WI-11 (part)
- **Depends on:** none · **Blocks:** TASK-08.2
- **INVEST:** ✓

**Screen / component:** name, email, message fields (COMP-01).
**User-visible behaviour:** unchanged visually; each field has a programmatic label and an (initially empty) error message element linked to it.
**States to cover:** idle.
**Accessibility:** visually hidden `<label>`s, `id`s, `aria-describedby`.
**Responsive / theme:** error text has light and dark variants.
**Contract used:** none.

**Acceptance criteria**
- **AC-1** Given a screen reader, when focusing each field, then its name ("Name", "Email", "Message") is announced, not only the placeholder.
- **AC-2** Given the DOM, when inspected, then each field references its error element via `aria-describedby`.

#### TASK-08.2: Invalid fields are flagged before sending (FE)
- **Type:** FE · **Parent:** STORY-08
- **Priority:** Should · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-13, AC-04.4, COMP-01, COMP-03, SDD §7.2 (invalid state), WI-11 (part)
- **Depends on:** TASK-01.7, ENB-02, TASK-08.1 · **Blocks:** TASK-08.3, TASK-09.2
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01).
**User-visible behaviour:** on submit, COMP-03 errors appear under each invalid field (replacing native browser bubbles); no request is sent; editing a field clears its error.
**States to cover:** invalid, idle.
**Accessibility:** `aria-invalid` on invalid fields; focus moves to the first invalid field.
**Responsive / theme:** both themes.
**Contract used:** COMP-03 `validateSubmission`.

**Acceptance criteria**
- **AC-1** Given an empty name and an invalid email, when the visitor submits, then a message appears under each of those fields and no request is sent.
- **AC-2** Given field errors, when shown, then focus is on the first invalid field and it has `aria-invalid="true"`.
- **AC-3** Given the visitor corrects a field, when they edit it, then that field's error clears.

#### TASK-08.3: Server-side field errors are shown like client ones (FE)
- **Type:** FE · **Parent:** STORY-08
- **Priority:** Should · **Wave:** W4 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-13, AC-04.4, COMP-01, API-01 `400 VALIDATION fields`, WI-11 (part)
- **Depends on:** TASK-08.2, TASK-01.5 · **Blocks:** TASK-08.4, TASK-06.4, TASK-09.2
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01).
**User-visible behaviour:** a `400 VALIDATION` response puts each `fields.*` message under its field; input kept.
**States to cover:** invalid (from server).
**Accessibility:** focus to the first invalid field; `aria-invalid`.
**Responsive / theme:** both themes.
**Contract used:** API-01.

**Acceptance criteria**
- **AC-1** Given API-01 returns `400 VALIDATION` with `fields.email`, when the response arrives, then the email error shows under the email field and focus moves there.
- **AC-2** Given that response, when shown, then all entered data is kept and the button is enabled again.

#### TASK-08.4: Verify field validation end to end (E2E)
- **Type:** E2E · **Parent:** STORY-08
- **Priority:** Should · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** AC-04.4, STORY-08 AC-2, NFR-04, WI-19 (part), WI-18 (field errors)
- **Depends on:** TASK-08.3, TASK-01.4 · **Blocks:** TASK-11.1
- **INVEST:** ✓

**Scenarios:** each required field empty; invalid email; message over 5,000 chars; server-side validation via a direct request with whitespace-only name.
**Preconditions / test data:** Preview; HTTP client.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given each invalid case in the browser, when submitted, then the matching field message appears and no row is added.
- **AC-2** Given a direct request with a whitespace-only name, when posted, then the response is `400 VALIDATION` with `fields.name`.
- **AC-3** Given VoiceOver, when a field error appears, then it is announced with its field.

---

### STORY-09: A recruiter can optionally share a phone number *(Blocked, Q-04)*
- **Type:** Story · **Priority:** Could · **Wave:** W5–W6 · **Size:** 3 tasks · **Status:** Blocked (Q-04)
- **Traces to:** US-05, BR-06, FR-14, AC-05.1, AC-05.2, COMP-01, COMP-03, COMP-04, API-04, SDD §7.1 `phone`, SDD A-11, WI-16
- **Depends on:** ENB-02, STORY-01, STORY-02 · **Blocks:** TASK-11.1 (only if not Withdrawn)
- **INVEST:** ✓

**User story:** As a recruiter, I want to optionally give my phone number so that the owner can call me if preferred.
**Demonstrable outcome:** submit with and without a phone; the number appears in the Sheet and owner email when given.
**Tasks:** TASK-09.1 (BE), TASK-09.2 (FE), TASK-09.3 (E2E). If Q-04 says "split into another ticket", all three become `Withdrawn` and WI-16 (2 pts) leaves the estimate.

**Acceptance criteria**
- **AC-05.1** Given the phone field is left blank, when the form is submitted, then submission succeeds.
- **AC-05.2** Given a phone number is entered, when the submission is accepted, then the number appears in the owner notification and the stored record.

#### TASK-09.1: Phone is validated, stored and included in the owner email (BE)
- **Type:** BE · **Parent:** STORY-09
- **Priority:** Could · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Blocked (Q-04)
- **Traces to:** FR-14, AC-05.1, AC-05.2, COMP-03, COMP-02, COMP-04, API-01, API-04, SDD §7.1, BRD A-06, WI-16 (part)
- **Depends on:** ENB-02, TASK-01.6, TASK-02.1 · **Blocks:** TASK-09.3
- **INVEST:** ✓

**Interface:** API-01 optional `phone`; API-02 `submission.phone`; API-04 owner notification.
**Behaviour:** empty is valid; otherwise lenient international format (6–30 chars, digits, spaces, `+().-`); stored in the `phone` column and listed in the owner email.
**Errors:** invalid phone → `400 VALIDATION` with `fields.phone`.
**Auth / security:** plain text; formula-injection escaping applies.
**Observability:** no phone in logs.

**Acceptance criteria**
- **AC-1** Given a request without `phone`, when posted, then it is accepted and the `phone` cell is empty.
- **AC-2** Given `+44 (0)20 7946-0958`, when posted, then it is stored in `phone` and appears in the owner email.
- **AC-3** Given `abc`, when posted, then the response is `400 VALIDATION` with `fields.phone`.

#### TASK-09.2: Form offers an optional phone field (FE)
- **Type:** FE · **Parent:** STORY-09
- **Priority:** Could · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Blocked (Q-04)
- **Traces to:** FR-14, AC-05.1, COMP-01, SDD §7.6, WI-16 (part)
- **Depends on:** TASK-08.2, TASK-08.3 · **Blocks:** TASK-09.3
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01); grid becomes name/email on row 1, phone on row 2.
**User-visible behaviour:** a field labelled "Phone (optional)"; invalid values get a field message like the other fields.
**States to cover:** idle, invalid.
**Accessibility:** label, `autoComplete="tel"`, `type="tel"`, error linked via `aria-describedby`.
**Responsive / theme:** mobile and desktop layouts; both themes.
**Contract used:** API-01 `phone`.

**Acceptance criteria**
- **AC-1** Given the form, when viewed on mobile and desktop, then a "Phone (optional)" field is shown in the agreed layout.
- **AC-2** Given the phone is left blank, when the visitor submits, then no phone error is shown and `phone` is omitted from the request.
- **AC-3** Given an invalid phone, when the visitor submits, then a message appears under the phone field.

#### TASK-09.3: Verify the optional phone field end to end (E2E)
- **Type:** E2E · **Parent:** STORY-09
- **Priority:** Could · **Wave:** W6 · **Size:** ≤ ½ day · **Status:** Blocked (Q-04)
- **Traces to:** AC-05.1, AC-05.2, WI-19, WI-16
- **Depends on:** TASK-09.1, TASK-09.2, TASK-01.4 · **Blocks:** TASK-11.1 (if not Withdrawn)
- **INVEST:** ✓

**Scenarios:** AC-05.1 (blank), AC-05.2 (UK and US formats), invalid phone.
**Preconditions / test data:** test relay; owner test inbox.
**Environments:** Vercel Preview.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given a blank phone, when submitted, then a row is stored with an empty `phone`.
- **AC-2** Given a valid phone, when submitted, then the number appears in the row and the owner email; evidence attached.

---

### STORY-10: Visitors are told how their details are used, and old Submissions are deleted *(Blocked, Q-05)*
- **Type:** Story · **Priority:** Should · **Wave:** W5–W6 · **Size:** 3 tasks · **Status:** Blocked (Q-05)
- **Traces to:** NFR-05, BRD §11 (retention), COMP-01, COMP-06, SDD §7.1 retention, §7.6 privacy note, SDD A-10, WI-08, WI-15
- **Depends on:** STORY-01 · **Blocks:** TASK-11.1 (only if not Withdrawn)
- **INVEST:** ✓

**User story:** As a visitor, I want to know how my details are used and that they aren't kept forever so that I can trust the form with them.
**Demonstrable outcome:** the privacy note shows under the button; a backdated test row is deleted by the monthly purge.
**Tasks:** TASK-10.1 (FE), TASK-10.2 (BE), TASK-10.3 (E2E)

**Acceptance criteria**
- **AC-1** *(derived, NFR-05)* Given the Contact form, when viewed, then a one-line note states that details are used only to reply and are stored privately for the agreed period.
- **AC-2** *(derived, BRD §11, COMP-06)* Given rows older than the retention period, when the monthly purge runs, then those rows are deleted and newer rows are kept.

#### TASK-10.1: Privacy note under the submit button (FE)
- **Type:** FE · **Parent:** STORY-10
- **Priority:** Should · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Blocked (Q-05 wording and period)
- **Traces to:** NFR-05, COMP-01, SDD §7.6, WI-15
- **Depends on:** TASK-06.1 (layout under the button) · **Blocks:** TASK-10.3
- **INVEST:** ✓

**Screen / component:** Contact form (COMP-01), below the submit button.
**User-visible behaviour:** the agreed one-line privacy note.
**States to cover:** static.
**Accessibility:** readable text, AA contrast in both themes.
**Responsive / theme:** wraps cleanly on mobile; both themes.
**Contract used:** none.

**Acceptance criteria**
- **AC-1** Given the Contact section, when viewed on mobile and desktop, then the note appears under the button with the wording agreed in Q-05.
- **AC-2** Given dark mode, when viewed, then the note meets AA contrast.

#### TASK-10.2: Rows older than the retention period are purged monthly (BE)
- **Type:** BE · **Parent:** STORY-10
- **Priority:** Should · **Wave:** W5 · **Size:** ≤ ½ day · **Status:** Blocked (Q-05)
- **Traces to:** NFR-05, BRD §11, COMP-06, SDD §7.1 retention, §9 Script Properties, WI-08
- **Depends on:** TASK-01.3, TASK-01.4 · **Blocks:** TASK-10.3
- **INVEST:** ✓

**Interface:** `purgeOldSubmissions` in `Code.gs`, run by a monthly time-driven trigger.
**Behaviour:** delete rows whose `submittedAt` is older than `RETENTION_MONTHS` (Script Property, default 24); install the trigger on the test deployment (production in TASK-11.1).
**Errors:** failures surface through Apps Script failed-execution notifications.
**Auth / security:** runs as the owner.
**Observability:** execution log records the count deleted (no PII).

**Acceptance criteria**
- **AC-1** Given rows dated 25 and 23 months ago with `RETENTION_MONTHS = 24`, when the purge runs, then only the 25-month row is deleted.
- **AC-2** Given the test project, when its triggers are listed, then a monthly trigger for `purgeOldSubmissions` exists.
- **AC-3** Given the header row, when the purge runs, then it is never deleted.

#### TASK-10.3: Verify privacy note and retention purge (E2E)
- **Type:** E2E · **Parent:** STORY-10
- **Priority:** Should · **Wave:** W6 · **Size:** ≤ ½ day · **Status:** Blocked (Q-05)
- **Traces to:** STORY-10 AC-1, AC-2, NFR-05, WI-08, WI-15
- **Depends on:** TASK-10.1, TASK-10.2 · **Blocks:** TASK-11.1 (if not Withdrawn)
- **INVEST:** ✓

**Scenarios:** note visible on Preview in both themes; manual run of the purge against backdated rows in the test Sheet.
**Preconditions / test data:** backdated rows in the test Sheet.
**Environments:** Vercel Preview; Apps Script test deployment.
**Selectors policy:** role or label first.

**Acceptance criteria**
- **AC-1** Given Preview, when the Contact section is viewed, then the agreed note is present; screenshot attached.
- **AC-2** Given backdated rows, when the purge is run manually, then only rows beyond the retention period are removed.

---

### STORY-11: The improved form is live and the spam reduction is measured
- **Type:** Story · **Priority:** Must · **Wave:** W7–W8 · **Size:** 2 tasks · **Status:** Ready (TASK-11.2 Blocked, Q-03)
- **Traces to:** US-01, AC-01.4, OBJ-01, SDD §9 rollout steps 2–5 and rollback, §8 Observability, ADR-01 consequences, WI-20, WI-21
- **Depends on:** STORY-01 to STORY-08 (and STORY-09/10 unless Withdrawn) · **Blocks:** none
- **INVEST:** ✓

**User story:** As the site owner, I want the new form live and its effect on spam measured so that I know the problem is solved.
**Demonstrable outcome:** a real production submission produces a row, owner email and auto-reply; two weeks later, the spam comparison is recorded.
**Tasks:** TASK-11.1 (INFRA), TASK-11.2 (INFRA)

**Acceptance criteria**
- **AC-1** *(derived, SDD §9 step 4)* Given the production release, when one real test submission is made, then the production Sheet row, owner email and auto-reply all appear.
- **AC-2** *(derived, SDD §9 rollback)* Given a problem after release, when the previous Vercel deployment is restored, then the old Web3Forms form works again.
- **AC-01.4** Given two weeks of operation after release, when spam received is compared with the pre-release baseline, then it has fallen by at least the agreed target (Q-03).

#### TASK-11.1: Release the new contact form to production (INFRA)
- **Type:** INFRA · **Parent:** STORY-11
- **Priority:** Must · **Wave:** W7 · **Size:** ≤ ½ day · **Status:** Ready (hosting per A-11 / Q-13)
- **Traces to:** SDD §9 rollout steps 2 (production relay), 3–4, rollback, NFR-03, INF-01–INF-05, WI-20, WI-09 (production part), WI-17 (production env vars)
- **Depends on:** TASK-01.8, TASK-02.2, TASK-03.3, TASK-04.3, TASK-04.4, TASK-05.6, TASK-06.3, TASK-06.4, TASK-07.3, TASK-08.4, ENB-01; TASK-09.3 and TASK-10.3 unless Withdrawn · **Blocks:** TASK-11.2
- **INVEST:** ✓

**Resource / config:** production Apps Script deployment bound to the production Sheet with its Script Properties (and the purge trigger if STORY-10 is in); production Vercel env vars (`CONTACT_RELAY_URL`, `CONTACT_RELAY_SECRET`, real Turnstile keys, `ALLOWED_HOSTNAMES`); merge to production.
**Environments affected:** production.
**Rollback:** Vercel instant rollback to the previous deployment; the Web3Forms key is kept until TASK-11.2.
**Cost note:** INF-01–INF-05, $0.

**Acceptance criteria**
- **AC-1** Given production, when one real submission is made, then the production Sheet row, the owner email and the auto-reply all arrive; evidence attached.
- **AC-2** Given the production client bundle, when inspected, then it contains only `NEXT_PUBLIC_TURNSTILE_SITE_KEY` and no server secret or relay URL.
- **AC-3** Given the previous deployment, when the owner checks the rollback option in Vercel, then it is available and the Web3Forms key is still valid.

#### TASK-11.2: Measure spam against the baseline and retire Web3Forms (INFRA)
- **Type:** INFRA · **Parent:** STORY-11
- **Priority:** Should · **Wave:** W8 (≥ 2 weeks after TASK-11.1) · **Size:** ≤ ½ day · **Status:** Blocked (Q-03 baseline and target; Q-14 retirement)
- **Traces to:** AC-01.4, OBJ-01, SDD §8 Observability, §9 rollout step 5, ADR-01 consequences, INF-06, WI-21
- **Depends on:** TASK-11.1 · **Blocks:** none
- **INVEST:** ✓

**Resource / config:** Turnstile analytics dashboard, production Sheet review; Web3Forms access key and form.
**Environments affected:** production (Web3Forms account).
**Rollback:** none needed once retired; before retirement, keep the key for rollback.
**Cost note:** INF-06 (presumed $0).

**Acceptance criteria**
- **AC-1** Given two weeks of production data, when Turnstile challenges failed and junk rows are compared with the pre-release baseline, then the reduction percentage is recorded against the target agreed in Q-03.
- **AC-2** Given the owner confirms retirement (Q-14), when the Web3Forms key is revoked, then the production form still works and no request goes to Web3Forms.

## 6. Enablers and Spikes

Both spikes sit under the story they de-risk most (TASK-01.1 under STORY-01, TASK-05.1 under STORY-05); see §5.

### ENB-01: Turnstile widget and keys are configured for every environment
- **Type:** Enabler
- **Priority:** Must · **Wave:** W2 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** ADR-02, SDD §9 (rollout step 1, env vars), NFR-03, INF-02, WI-17 (Turnstile part), Q-08 (EST Q-09)
- **Depends on:** TASK-05.1 · **Blocks:** TASK-05.2, TASK-05.4, TASK-11.1
- **INVEST:** ✓

**Why needed:** STORY-05 (and through it STORY-01–03 E2E and STORY-11) can't run without a widget, site key, secret key and hostname allow-list. Without it, the widget doesn't render and the route can't verify tokens.
**Scope:** create the production Turnstile widget (managed mode; production domain + `localhost`, plus Preview per the TASK-05.1 decision); set `NEXT_PUBLIC_TURNSTILE_SITE_KEY`, `TURNSTILE_SECRET_KEY` and `ALLOWED_HOSTNAMES` for Production and Preview in Vercel (Preview with Cloudflare test keys per A-07); `.env.local` with test keys. Nothing else.

**Acceptance criteria**
- **AC-1** Given the Cloudflare dashboard, when inspected, then one managed-mode widget exists with the agreed hostnames.
- **AC-2** Given Vercel Production and Preview, when env vars are listed, then all three are present and the secret key has no `NEXT_PUBLIC_` prefix.
- **AC-3** Given the repo, when searched, then no Turnstile key value is committed.

### ENB-02: Shared submission validation rules (COMP-03)
- **Type:** Enabler
- **Priority:** Must · **Wave:** W1 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** COMP-03, FR-13, FR-15, SDD §7.1 field limits, §7.3, WI-02
- **Depends on:** none · **Blocks:** TASK-01.5, TASK-08.2, TASK-09.1
- **INVEST:** ✓

**Why needed:** STORY-01 (server validation, FR-15), STORY-08 (client field errors) and STORY-09 (phone rule) use the same rules. Without one module the client and server would drift and show inconsistent messages.
**Scope:** `app/lib/contact/validation.js` with `validateSubmission(input) → {valid, errors}` for name (1–100), email (≤ 254, pragmatic pattern) and message (1–5,000), with trimming. Phone rule is added by TASK-09.1.

**Acceptance criteria**
- **AC-1** Given a valid input, when validated, then `{valid:true, errors:{}}` is returned.
- **AC-2** Given an empty name, a 255-char email and a 5,001-char message, when validated, then `errors` has a message for each of `name`, `email` and `message`.
- **AC-3** Given leading and trailing spaces only, when validated, then the field counts as empty.

## 7. Coverage Matrix

**BRD functional requirements**

| Source ID | Priority | Issues | Notes |
|---|---|---|---|
| FR-01 | Must | TASK-04.1, TASK-04.2, TASK-05.2, TASK-05.4 | |
| FR-02 | Should | TASK-05.4, TASK-05.5, TASK-05.6 | FLOW-03 |
| FR-03 | Must | TASK-04.2, TASK-04.3, TASK-05.2, TASK-05.3, TASK-01.6 | |
| FR-04 | Must | TASK-05.2, TASK-05.3 | |
| FR-05 | Must | TASK-03.1 | |
| FR-06 | Should | TASK-03.1 | Wording A-08 / Q-06 |
| FR-07 | Must | STORY-02, TASK-02.1, TASK-02.2 | |
| FR-08 | Must | TASK-01.2, TASK-01.3 | |
| FR-09 | Should | TASK-01.2, TASK-01.8 | Sheets UI; no build work (SDD ADR-03) |
| FR-10 | Must | TASK-01.7, TASK-06.1 | |
| FR-11 | Must | TASK-06.2, TASK-06.3 | |
| FR-12 | Should | TASK-07.1, TASK-07.2 | |
| FR-13 | Should | ENB-02, TASK-01.5, TASK-08.1–08.3 | |
| FR-14 | Could | TASK-09.1, TASK-09.2 | Blocked (Q-04) |
| FR-15 | Must | ENB-02, TASK-01.5, TASK-02.1, TASK-03.1, TASK-03.2 | |

**BRD acceptance criteria**

| Source ID | Issues | Notes |
|---|---|---|
| AC-01.1 | STORY-04, STORY-05, TASK-04.4, TASK-05.6 | Split: honeypot (STORY-04) / bot check (STORY-05) |
| AC-01.2 | STORY-05, TASK-05.6 | |
| AC-01.3 | STORY-05, TASK-05.2, TASK-05.3, TASK-05.6 | |
| AC-01.4 | STORY-11, TASK-11.2 | Blocked: baseline/target (Q-03) |
| AC-02.1 | STORY-03, TASK-03.1, TASK-03.3 | |
| AC-02.2 | STORY-03, TASK-03.1, TASK-03.3 | |
| AC-02.3 | STORY-03, TASK-03.2, TASK-03.3 | |
| AC-03.1 | STORY-01, TASK-01.3, TASK-01.8 | |
| AC-03.2 | STORY-01, TASK-01.8 | |
| AC-03.3 | STORY-01, TASK-01.2, TASK-01.8 | |
| AC-04.1 | STORY-06, TASK-06.1, TASK-06.3 | |
| AC-04.2 | STORY-06, TASK-06.2, TASK-06.3 | |
| AC-04.3 | STORY-07, TASK-07.1, TASK-07.2, TASK-07.3 | |
| AC-04.4 | STORY-08, TASK-08.2, TASK-08.3, TASK-08.4 | |
| AC-04.5 | STORY-06, TASK-06.1, TASK-06.4 | |
| AC-05.1 | STORY-09, TASK-09.1–09.3 | Blocked (Q-04) |
| AC-05.2 | STORY-09, TASK-09.1, TASK-09.3 | Blocked (Q-04) |

**Non-functional requirements (BRD)**

| Source ID | Issues | Notes |
|---|---|---|
| NFR-01 | All (free tiers); TASK-11.1 cost note | |
| NFR-02 | TASK-05.4, TASK-05.6 | |
| NFR-03 | TASK-01.4, TASK-01.7, ENB-01, TASK-11.1 | |
| NFR-04 | TASK-04.1, TASK-06.1, TASK-06.4, TASK-08.1, TASK-08.4, TASK-05.6 | |
| NFR-05 | TASK-01.2, STORY-10 | Blocked (Q-05) |
| NFR-06 | TASK-01.6, TASK-02.1, TASK-03.1, TASK-07.2 | Proactive alert not designed: **Gap**, Q-11 |
| NFR-07 | TASK-01.1, TASK-03.3 | |
| NFR-08 | TASK-05.4 | |
| NFR-09 | TASK-05.4, TASK-06.1, TASK-06.4 | |

**SDD design elements**

| Source ID | Issues | Notes |
|---|---|---|
| COMP-01 ContactForm | TASK-01.7, 04.1, 05.4, 05.5, 06.1, 06.2, 07.1, 08.1–08.3, 09.2, 10.1 | |
| COMP-02 Contact Route Handler | TASK-01.5, 01.6, 04.2, 05.2, 05.3, 09.1 | |
| COMP-03 Validation module | ENB-02, TASK-09.1 | |
| COMP-04 Submission Relay | TASK-01.1, 01.3, 01.4, 02.1, 03.1, 03.2, 04.3, 07.2, 09.1, 11.1 | |
| COMP-05 Submissions Sheet | TASK-01.2, 01.3 | |
| COMP-06 Retention job | TASK-10.2 | Conditional, Blocked (Q-05) |
| API-01 | TASK-01.5, 01.6, 01.7, 04.2, 05.2, 06.2, 08.3 | |
| API-02 | TASK-01.1, 01.3, 01.6, 04.3, 07.2 | |
| API-03 | TASK-05.1, 05.2, 05.3 | |
| API-04 | TASK-01.1, 02.1, 03.1, 03.2 | |
| FLOW-01 | TASK-01.8, 02.2, 03.3 | |
| FLOW-02 | TASK-04.2, 04.4, 05.2, 05.6 | |
| FLOW-03 | TASK-05.5, 05.6 | |
| ADR-01 (Proposed) | TASK-01.1 (SPIKE) → gates W2+ | Q-01 |
| ADR-02 (Proposed) | TASK-05.1 (SPIKE) → gates ENB-01 | Q-01, Q-08. **Spike not in estimate** |
| ADR-03 (Proposed) | TASK-01.1 (SPIKE) → gates TASK-01.2 | Q-01 |
| ADR-04 (Proposed) | TASK-01.1 (SPIKE) → gates TASK-02.1, 03.1 | Q-01 |

**Estimate work items** (half-day tasks vs points; flagged, not re-estimated)

| Source ID | Pts | Issues | Notes |
|---|---|---|---|
| WI-01 | 2 | TASK-01.1 | |
| WI-02 | 2 | ENB-02 | |
| WI-03 | 3 (2–5) | TASK-01.5, TASK-04.2 | |
| WI-04 | 3 (2–5) | TASK-05.2, TASK-05.3 | |
| WI-05 | 3 (2–5) | TASK-01.6 | Dense for ½ day; split if needed |
| WI-06 | 5 (3–8) | TASK-01.3, TASK-04.3, TASK-07.2 | |
| WI-07 | 3 (3–5) | TASK-02.1, TASK-03.1, TASK-03.2 | |
| WI-08 | 2 (1–3) | TASK-10.2 | Blocked (Q-05) |
| WI-09 | 2 | TASK-01.2, TASK-01.4, TASK-11.1 (production relay) | |
| WI-10 | 5 | TASK-01.7, TASK-06.2, TASK-07.1 | |
| WI-11 | 3 | TASK-08.1, TASK-08.2, TASK-08.3 | |
| WI-12 | 5 (3–8) | TASK-05.4, TASK-05.5 (+ TASK-05.1 spike) | Dense; spike de-risks |
| WI-13 | 1 | TASK-04.1 | |
| WI-14 | 2 | TASK-06.1 | |
| WI-15 | 1 | TASK-10.1 | Blocked (Q-05) |
| WI-16 | 2 (2–3) | TASK-09.1, TASK-09.2, TASK-09.3 | Blocked (Q-04); 3 tasks for 2 pts |
| WI-17 | 1 | ENB-01, TASK-01.4 (relay env vars), TASK-11.1 (production env vars) | |
| WI-18 | 2 | TASK-06.4, plus a11y ACs in TASK-05.6, TASK-08.4 | |
| WI-19 | 3 | TASK-01.8, 02.2, 03.3, 04.4, 05.6, 06.3, 07.3, 08.4, 09.3, 10.3 | **10 E2E tasks for 3 pts** — flagged |
| WI-20 | 1 | TASK-11.1 | |
| WI-21 | 1 | TASK-11.2 | Blocked (Q-03) |
| — (not estimated) | — | TASK-05.1 | Added SPIKE for `Proposed` ADR-02 / EST Q-09 |

**Gaps (not turned into issues)**

| Source | Issues | Notes |
|---|---|---|
| NFR-06 proactive owner alert for failed emails (EST Q-10) | — | **Gap**: not in the SDD. Q-11 |
| Automated test framework / Playwright (EST Q-08, SDD R-07) | — | **Gap**: E2E tasks are scripted manual runs. Q-07 |
| BRD Domain Model / `RULE-` / `TR-` IDs | — | None in the BRD; SDD §7.3 rule enforcement is traced via FRs |
| Out of scope (BRD §5.2): paid backend, admin UI, CRM, other sections, multi-language, Footer links | — | No issues, by design |

## 8. Assumptions

| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|
| A-01 | Proceeding on **draft** BRD/SDD/EST v0.1 with every `Proposed` ADR's recommended option (ADR-01 Option 2, ADR-02 Option 1, ADR-03 Option 1, ADR-04 Option 1). SPIKEs TASK-01.1 and TASK-05.1 gate the dependent work and capture the owner's decision. | Re-plan W2–W4; new IDs appended, old ones `Withdrawn` | Q-01 |
| A-02 | No coding standards document exists; the DoR/DoD in §3 are skill defaults. | DoR/DoD change; some ACs may need updates | Q-15 |
| A-03 | One developer (the owner) builds everything; waves are sequencing aids rather than parallel lanes. | Capacity and lanes change | Q-02 |
| A-04 | If ADR-01 falls back to Option 4 (Apps Script only), TASK-01.5, 01.6, 04.2, 05.2, 05.3 and the FE error mapping change substantially; this backlog would be re-planned, not patched. | Large re-plan | Q-01 |
| A-05 | E2E tasks are scripted **manual** runs on Vercel Preview (SDD R-07, EST A-05), written role/label-first so they can become Playwright tests later. No test framework is added. | Extra unestimated work if automated tests are required | Q-07 |
| A-06 | No GitHub Issues are created (non-interactive; no preview approved). | — | Q-09 |
| A-07 | Vercel Preview uses Cloudflare's test keys (EST Q-09 suggested answer), pending TASK-05.1. | ENB-01 and E2E preconditions change | Q-08 |
| A-08 | Auto-reply uses the BRD Q-06 suggested wording, sender name and a 500-char truncated copy, rate-limited to one per address per hour (SDD A-09). | TASK-03.1/03.2 text and rules change (small) | Q-06 |
| A-09 | Honeypot hits are silently dropped with a fake success; partial success (stored but email failed) shows success to the visitor (SDD A-07, A-08). | TASK-04.2, TASK-01.6 behaviour changes | Q-12 |
| A-10 | Phone field (STORY-09) and retention/privacy (STORY-10) are planned but **Blocked** until the owner decides; if declined they become `Withdrawn`. | −3 tasks each | Q-04, Q-05 |
| A-11 | Production stays on Vercel Hobby from this repo (SDD A-12). | TASK-11.1 changes; possible cost | Q-13 |
| A-12 | Points aren't converted into days (no velocity); the cross-check in §2 is relative only. | — | Q-02 |
| A-13 | Production relay deployment and production env vars are done in the release task (TASK-11.1), not earlier, so no public relay without the secret check ever exists in production. | — | — |
| A-14 | No release date; waves are not mapped to calendar dates. | Must-only scope may need cutting | Q-10 |

## 9. Open Questions

| ID | Question | Ask (role) | Blocks |
|---|---|---|---|
| Q-01 | Approve ADR-01–ADR-04 (Route Handler + Apps Script + Sheet + Gmail MailApp; Turnstile + honeypot) and the BRD/SDD drafts, and confirm a free Vercel function is OK (BRD Q-04, SDD Q-01–Q-03)? | Kashaf B. (owner) | Outputs of TASK-01.1 and TASK-05.1, so everything in W2+ |
| Q-02 | Who will build this (team size, roles) and with what availability? | Kashaf B. | Capacity, lanes (§4) |
| Q-03 | What is today's weekly spam count and the target reduction (BRD Q-01, SDD Q-11)? Can counting start now? | Kashaf B. | TASK-11.2 |
| Q-04 | Include the optional phone field in PORT-27 or split it into another ticket (BRD Q-05, SDD Q-06)? | Kashaf B. | STORY-09 (TASK-09.1–09.3) |
| Q-05 | Retention period and exact privacy-note wording (BRD Q-07, SDD Q-05)? | Kashaf B. | STORY-10 (TASK-10.1–10.3) |
| Q-06 | Final auto-reply wording, sender name, and whether to include a full, truncated or no message copy (BRD Q-06, SDD Q-07)? | Kashaf B. | TASK-03.1 (assumed meanwhile, A-08) |
| Q-07 | Must the Definition of Done include automated tests (Playwright for story ACs, unit tests for COMP-03)? If yes, a Playwright set-up enabler and re-estimate are needed (EST Q-08). | Kashaf B. / Testing phase | All E2E tasks; DoD |
| Q-08 | Turnstile on Vercel Preview: test keys or add the Preview hostname (EST Q-09)? | Kashaf B. / SDD author | ENB-01 (answered by TASK-05.1) |
| Q-09 | Create these as GitHub Issues? If so: which repo, label set (`type:*`, `story`, `enabler`, `wave:W1…`) and one milestone per wave? | Kashaf B. | GitHub creation only |
| Q-10 | Is there a target release date for PORT-27 (EST Q-03)? | Kashaf B. | Wave scheduling; Must-only cut |
| Q-11 | Should the owner get a proactive alert when an owner notification or auto-reply fails (NFR-06), beyond the Sheet columns (EST Q-10)? If yes, the SDD needs a design change before an issue can be written. | Kashaf B. / SDD author | Nothing yet (gap) |
| Q-12 | Confirm silent drop for honeypot hits and "success" when stored but an email failed (BRD Q-09, SDD Q-08)? | Kashaf B. | TASK-04.2, TASK-01.6 (assumed, A-09) |
| Q-13 | Confirm production hosting is Vercel Hobby from this repo and its non-commercial terms are fine (SDD Q-10)? | Kashaf B. | TASK-11.1 |
| Q-14 | OK to retire Web3Forms entirely after the two-week overlap (SDD Q-02)? | Kashaf B. | TASK-11.2 |
| Q-15 | Is there a coding standards document planned? Are the default DoR/DoD in §3 acceptable meanwhile? | Kashaf B. | DoR/DoD |
