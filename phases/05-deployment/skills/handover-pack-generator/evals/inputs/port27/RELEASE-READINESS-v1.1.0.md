# Release Readiness: v1.1.0 — PORT-27 Contact Form

| Field | Value |
|---|---|
| Verdict | **Go** (release owner: delivery lead, 2026-11-02) |
| Released | v1.0.0 on 2026-10-30 (tag `v1.0.0`); v1.1.0 on 2026-11-02 (tag `v1.1.0`) |

## Release notes (cumulative)

| Story | What visitors / the owner get | Evidence |
|---|---|---|
| STORY-01 | Genuine enquiries are saved as rows in the private `Submissions` Sheet | PR #44, #47; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-02 | The owner is emailed about every saved submission | PR #52; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-03 | The visitor gets an auto-reply ("within 2 business days") | PR #53; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-05 | Submissions without a valid Turnstile check are rejected | PR #55, #56; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-06 | Styled success and error messages, announced to screen readers | PR #58; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-08 | Field-level validation messages | PR #59; verified for v1.0.0 (RELEASE-READINESS-v1.0.0, not in this pack) |
| STORY-04 | Honeypot-filled submissions are silently dropped (v1.1.0) | PR #48, #61; TC-001–TC-023 passed (TEST-CASES-PORT-27) |
| STORY-07 | No accidental duplicate submissions (v1.1.0) | PR #62, #63; TC-024–TC-045 passed; TC-046 Blocked (see KI-03) |

## Not in these releases
- STORY-09 optional phone field — Option C, not selected (SOW §6.2).
- STORY-10 privacy note and retention purge — **blocked** (BRD Q-05, retention period undecided). Not built.
- STORY-11 TASK-11.2 spam measurement and Web3Forms retirement — in progress (W8, due ≥ 2 weeks after release). Web3Forms key still active as the rollback path.

## Known issues
| ID | Issue | Impact | Workaround | Source |
|---|---|---|---|---|
| KI-01 | A browser that autofills hidden fields can trip the honeypot, so a genuine enquiry is silently dropped | Rare lost enquiry; the visitor sees success | Visitors can email the owner directly (address in the footer); owner reviews Vercel logs for `honeypot_drop` events weekly | SDD R-13; TC-016–TC-018 notes |
| KI-02 | The Turnstile widget doesn't render on Preview URLs whose hostname isn't in the widget's allowed list | Preview testing blocked for new branch URLs | Add the Preview hostname in the Cloudflare dashboard (owner's account) | TASK-05.1 findings |
| KI-03 | Behaviour for a request with a missing or malformed submissionId not verified (TC-046 Blocked) | Unknown; normal form use always sends one | None needed for normal use; verify when the test relay is available | TEST-CASES TC-046 |
