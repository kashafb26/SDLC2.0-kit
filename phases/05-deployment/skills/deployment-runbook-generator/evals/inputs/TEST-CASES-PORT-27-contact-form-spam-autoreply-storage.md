# Test Cases: Contact Form Improvements — Honeypot (STORY-04) and Duplicate Prevention (STORY-07)

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | TEST-CASES-PORT-27 |
| Version / Status | 0.1 · Draft — pending QA review (non-interactive run: questions recorded in §8, assumptions in §7) |
| Date | 2026-10-20 |
| Scope | STORY-04 (Honeypot-filled submissions are silently dropped: TASK-04.1–04.4) and STORY-07 (A visitor can't send the same message twice by accident: TASK-07.1–07.3). Other stories are out of scope for this version; later scopes append new `TC-` IDs to this document. |
| Traces to | BRD-PORT-27 v0.1 (Draft) · SDD-PORT-27 v0.1 (Draft, ADR-01–ADR-04 `Proposed`) · TEST-PLAN-PORT-27: **none yet** (A-01) · BACKLOG-PORT-27 v0.1 (Draft) · STD-sample-portfolio v0.1 (STD-TST-* `Proposed`) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-20 | Claude (draft) | Initial cases for STORY-04 and STORY-07 |

**Approvals** (once approved, `TC-` IDs are permanent; revisions append IDs and mark dropped ones `Withdrawn`)

| Name | Role | Decision | Date |
|---|---|---|---|
| Kashaf B. | Owner / QA | Pending | |

## 2. Summary
- Cases: 46 (E2E 6, API 21, Component 10, Unit 3, Manual 6)
- By type: Positive 9 · Negative 15 · Boundary 5 · State 7 · Decision 4 · NFR 6
- Priority: P1 13 · P2 26 · P3 7 · Automation candidates: 26 (all runnable as scripted manual runs until tooling exists, A-06)
- Blocked: 6 — TC-006 (Q-01), TC-007 (Q-02), TC-008 (Q-03), TC-038 (Q-05), TC-032 (Q-06), TC-046 (Q-07)
- Note: the application code for this design isn't written yet (`sample-portfolio` still posts straight to Web3Forms from `app/components/Contact.jsx`, with no `app/api/contact` route and no `integrations/apps-script/`). These cases are written against the SDD/backlog contract (A-02).

## 3. Test Conditions
| # | Condition | Source (AC / RULE / TR / NFR / API error) | Technique | Cases |
|---|---|---|---|---|
| C-01 | Honeypot filled → no row, no owner email, no auto-reply | AC-01.1 (honeypot part), AC-02.3, FR-03, SDD §7.3, FLOW-02 | AC-based | TC-001 |
| C-02 | Honeypot filled → silent `200 {ok:true}` | TASK-04.2 AC-1, SDD §7.3 (A-07) | AC-based / SDD error | TC-001, TC-002 |
| C-03 | Honeypot filled → neither siteverify nor relay is called | TASK-04.2 AC-2 | AC-based | TC-002 |
| C-04 | Honeypot partitions: empty (valid) / non-empty (invalid) / length boundary 0→1 / whitespace-only / key absent | API-01 request (`website` expected empty), SDD §7.3 | Equivalence partitioning, BVA | TC-003, TC-005, TC-006, TC-007 |
| C-05 | Honeypot check runs before the Turnstile check | TASK-04.2 behaviour ("stop before Turnstile and relay calls") | Decision table | TC-004 |
| C-06 | Honeypot filled together with invalid fields: which check wins | SDD FLOW-01 order vs §7.3 (silent) | Decision table | TC-008 |
| C-07 | Honeypot hit is logged as `rejected:honeypot` with no PII | TASK-04.2 AC-3, SDD §8 Observability | AC-based | TC-009 |
| C-08 | Visitor whose submission is honeypot-dropped sees normal success | SDD §7.3 / A-07, STORY-04 demonstrable outcome | AC-based | TC-010 |
| C-09 | Genuine form sends `website: ""` in the API-01 payload | TASK-01.7 AC-1 (contract used by STORY-04), API-01 | AC-based | TC-011 |
| C-10 | Honeypot invisible at mobile and desktop widths | TASK-04.1 AC-1 | AC-based / NFR | TC-012 |
| C-11 | Keyboard focus never lands on the honeypot | TASK-04.1 AC-2, NFR-04 | NFR | TC-013 |
| C-12 | Honeypot has `aria-hidden`, `tabIndex=-1`, `autoComplete="off"`, name `website` | SDD ADR-02, §7.6 | Error guessing (R-06) | TC-014 |
| C-13 | Screen reader doesn't announce the honeypot | TASK-04.1 AC-3, NFR-04 | NFR | TC-015 |
| C-14 | Browser autofill leaves the honeypot empty and the genuine submission is stored (Chrome, Safari, Firefox) | STORY-04 AC-3, SDD R-06, TASK-04.4 AC-3 | Equivalence partitioning (browser engine) | TC-016, TC-017, TC-018 |
| C-15 | Relay call without secret → `UNAUTHORIZED`, nothing stored or sent | STORY-04 AC-2, TASK-04.3 AC-1, API-02 | AC-based / SDD error | TC-019 |
| C-16 | Relay call with wrong secret → nothing stored, no email | TASK-04.3 AC-2 | AC-based / partition | TC-020 |
| C-17 | Relay call with empty-string secret → rejected | TASK-04.3, API-02 auth | Equivalence partitioning | TC-021 |
| C-18 | Relay call with correct secret → processed | TASK-04.3 AC-3 | AC-based (positive) | TC-022 |
| C-19 | Relay rejection logged without secret or payload | TASK-04.3 Auth/Observability, NFR-03 | NFR | TC-023 |
| C-20 | Second click while sending sends no second request | AC-04.3, TASK-07.1 AC-1 | AC-based | TC-024, TC-033 |
| C-21 | Enter key (implicit submit) while sending sends no second request | AC-04.3, SDD §7.2 | Error guessing | TC-025 |
| C-22 | Sending state: `disabled`, `aria-busy="true"`, label "Sending…" | TASK-07.1 AC-2, SDD §7.2, §7.6 | State transition (idle → sending) | TC-026 |
| C-23 | Sending state styling: reduced opacity, not-allowed cursor, both themes | TASK-07.1, SDD §7.6, NFR-09 | NFR (visual) | TC-027 |
| C-24 | Button re-enabled after success | TASK-07.1, SDD §7.2 (sending → success) | State transition | TC-028 |
| C-25 | Button re-enabled after error; input kept | TASK-07.1, SDD §7.2 (sending → error) | State transition | TC-029 |
| C-26 | Retry after error reuses the same `submissionId` | TASK-07.1 AC-3, SDD §7.1, §7.2 (error → sending) | State transition | TC-030 |
| C-27 | New `submissionId` (UUID v4) after success | TASK-07.1 AC-3, SDD §7.1, §7.2 | State transition | TC-031 |
| C-28 | Retry after the visitor edits fields following an error | SDD §7.1/§7.2 (silent) | Error guessing | TC-032 |
| C-29 | Double click end to end → one row, one owner email, one auto-reply | TASK-07.3 AC-1 | AC-based (E2E) | TC-033 |
| C-30 | Relay: repeated `submissionId` within 10 min → `duplicate:true`, no new row or email | STORY-07 AC-2, TASK-07.2 AC-1, SDD §7.3 | AC-based / SDD error | TC-034 |
| C-31 | Route maps a relay duplicate to `200 {ok:true}` (visitor sees success) | STORY-07 AC-2, API-01, API-02 | AC-based | TC-035 |
| C-32 | Retry after a client timeout where the first request reached the relay → one row, success | TASK-07.3 AC-2, STORY-07 AC-2 | AC-based (E2E) | TC-036 |
| C-33 | Dedupe window boundary: below (9 min) / on (10 min) / above (11 min) | SDD §7.3 (10 min), TASK-07.2 | BVA | TC-037, TC-038, TC-039 |
| C-34 | Same `submissionId` sent concurrently → one row (script lock) | SDD API-02 (lock), TASK-07.2 | Error guessing | TC-040 |
| C-35 | Two different submissions at the same moment → both rows intact | TASK-07.2 AC-2 | AC-based | TC-041 |
| C-36 | Lock timeout → `ok:false`, nothing stored or sent | TASK-07.2 Errors | SDD error | TC-042 |
| C-37 | Retry after a store failure is processed (not treated as duplicate) | API-02 processing order (cache last) | Error guessing | TC-043 |
| C-38 | Dedupe runs after the secret check | TASK-07.2 Auth, API-02 processing order | Decision table | TC-044 |
| C-39 | Same content with a new `submissionId` is a new Submission (dedupe is by id, not content) | SDD §7.1, §7.3 | Equivalence partitioning | TC-045 |
| C-40 | Missing or malformed `submissionId` in API-01 | API-01 request (silent on validation) | Error guessing | TC-046 |

## 4. Test Cases

### STORY-04: Honeypot-filled submissions are silently dropped

### TC-001: Honeypot-filled request to the deployed route is accepted silently and produces no row or email
- **Traces:** AC-01.1, AC-02.3, FR-01, FR-03, STORY-04, TASK-04.2, TASK-04.4, FLOW-02
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** No (the result is checked by inspecting the test Sheet and two Gmail accounts; run as a scripted manual run until test tooling exists, A-06)
- **Status:** Ready
- **Preconditions:** Vercel Preview deployed with the STORY-04 build, wired to the test relay and test Sheet (A-04). Note the current row count of the test Sheet `Submissions` tab, the owner test inbox and the test relay account's Gmail Sent folder.
- **Test data:** TD-02 bot payload: `{"submissionId":"3f6c2a9e-1b7d-4c8e-9a2f-000000000001","name":"Bot Bravo","email":"bot.bravo@example.com","message":"Buy cheap widgets now","website":"https://cheap-widgets.example.com","turnstileToken":"<TD-05 always-pass dummy token>"}`

**Steps**
1. POST TD-02 to `<preview-url>/api/contact` with `Content-Type: application/json` using an HTTP client.
2. Record the HTTP status and body.
3. Wait 5 minutes.
4. Check the test Sheet, the owner test inbox and the test relay account's Gmail Sent folder.

**Expected result**
- Response is `200` with body `{"ok":true}` (per A-03).
- No new row in the test Sheet; no row with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000001`.
- No "New portfolio enquiry from Bot Bravo" email in the owner test inbox.
- No "Thanks for getting in touch" email to `bot.bravo@example.com` in the Sent folder.

### TC-002: Honeypot hit makes no siteverify or relay call
- **Traces:** AC-01.1, FR-03, STORY-04, TASK-04.2, API-01, API-03, API-02
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** Yes (route-handler test with `fetch` mocked, per STD-TST-06)
- **Status:** Ready
- **Preconditions:** `POST` from `app/api/contact/route.js` invoked in a test with global `fetch` mocked; `TURNSTILE_SECRET_KEY`, `CONTACT_RELAY_URL`, `CONTACT_RELAY_SECRET` set to test values.
- **Test data:** TD-02 (`website: "https://cheap-widgets.example.com"`)

**Steps**
1. Call the route handler with a JSON request containing TD-02.
2. Inspect the mocked `fetch` calls and the response.

**Expected result**
- Response is `200 {"ok":true}` (per A-03).
- `fetch` was not called with `https://challenges.cloudflare.com/turnstile/v0/siteverify`.
- `fetch` was not called with `CONTACT_RELAY_URL`.

### TC-003: Single-character honeypot value is treated as filled
- **Traces:** AC-01.1, FR-01, STORY-04, TASK-04.2, SDD §7.3
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Ready
- **Preconditions:** As TC-002.
- **Test data:** TD-01 genuine fields with `website: "x"` (length 1, the first non-empty length); `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000003`

**Steps**
1. Call the route handler with the payload.
2. Inspect the response and the mocked `fetch` calls.

**Expected result**
- Response is `200 {"ok":true}` (per A-03).
- Neither siteverify nor the relay URL was called.

### TC-004: Honeypot check wins over a missing Turnstile token
- **Traces:** AC-01.1, FR-01, STORY-04, TASK-04.2, FLOW-02
- **Level:** API
- **Type:** Decision
- **Priority:** P1
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Ready
- **Preconditions:** As TC-002.
- **Test data:** TD-02 with the `turnstileToken` property removed

**Steps**
1. Call the route handler with the payload.
2. Inspect the response and the mocked `fetch` calls.

**Expected result**
- Response is `200 {"ok":true}`, not `403 BOT_CHECK_FAILED` (honeypot check stops processing before Turnstile, TASK-04.2; silent drop per A-03).
- Siteverify was not called.

### TC-005: Empty honeypot lets a valid submission continue to the bot check and relay
- **Traces:** FR-01, STORY-04, TASK-04.2, API-01, FLOW-01
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes (route-handler test; siteverify mocked to `{success:true, hostname:"localhost"}`, relay mocked to `{ok:true, stored:true, ownerNotification:"sent", autoReply:"sent"}`)
- **Status:** Ready
- **Preconditions:** As TC-002; `ALLOWED_HOSTNAMES` includes `localhost`.
- **Test data:** TD-01 with `website: ""`, `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000005`

**Steps**
1. Call the route handler with the payload.
2. Inspect the mocked `fetch` calls and the response.

**Expected result**
- Siteverify was called once.
- The relay URL was called once with body `{secret, submission:{submissionId:"3f6c2a9e-1b7d-4c8e-9a2f-000000000005", submittedAt, name, email, message}}`.
- Response is `200 {"ok":true}`.

### TC-006: Whitespace-only honeypot value
- **Traces:** FR-01, STORY-04, TASK-04.2, SDD §7.3
- **Level:** API
- **Type:** Boundary
- **Priority:** P2
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Blocked (Q-01)
- **Preconditions:** As TC-005 (siteverify and relay mocked to succeed).
- **Test data:** TD-01 with `website: "   "` (three spaces)

**Steps**
1. Call the route handler with the payload.
2. Inspect the response and the mocked `fetch` calls.

**Expected result**
- Per Q-01: either (a) treated as empty — siteverify and relay are each called once and the response is `200 {"ok":true}`; or (b) treated as filled — `200 {"ok":true}` with no siteverify or relay call.

### TC-007: Request with no `website` property at all
- **Traces:** FR-01, STORY-04, TASK-04.2, API-01
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Blocked (Q-02)
- **Preconditions:** As TC-005.
- **Test data:** TD-01 with the `website` property removed from the JSON body

**Steps**
1. Call the route handler with the payload.
2. Inspect the response and the mocked `fetch` calls.

**Expected result**
- Per Q-02: either (a) treated as empty — processing continues to siteverify and relay, `200 {"ok":true}`; or (b) rejected — response status/code per Q-02 and no siteverify or relay call.

### TC-008: Honeypot filled and fields invalid at the same time
- **Traces:** FR-01, FR-13, STORY-04, TASK-04.2, SDD §7.3, FLOW-01
- **Level:** API
- **Type:** Decision
- **Priority:** P2
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Blocked (Q-03)
- **Preconditions:** As TC-002.
- **Test data:** `{"submissionId":"3f6c2a9e-1b7d-4c8e-9a2f-000000000008","name":"","email":"not-an-email","message":"","website":"https://cheap-widgets.example.com","turnstileToken":"<dummy>"}`

**Steps**
1. Call the route handler with the payload.
2. Inspect the response and the mocked `fetch` calls.

**Expected result**
- Per Q-03: either (a) honeypot first — `200 {"ok":true}`; or (b) validation first — `400` with `code:"VALIDATION"` and `fields.name`, `fields.email`, `fields.message`.
- In both cases neither siteverify nor the relay is called.

### TC-009: Honeypot hit writes one `rejected:honeypot` log line without PII
- **Traces:** STORY-04, TASK-04.2, SDD §8 Observability, STD-LOG-02
- **Level:** API
- **Type:** NFR
- **Priority:** P2
- **Automate:** Yes (route-handler test spying on `console.log`)
- **Status:** Ready
- **Preconditions:** As TC-002, with `console.log` spied.
- **Test data:** TD-02 (`submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000001`)

**Steps**
1. Call the route handler with TD-02.
2. Collect every `console.log` call made during the request.

**Expected result**
- Exactly one log line is written: `{event:"contact_submit", outcome:"rejected:honeypot", submissionId:"3f6c2a9e-1b7d-4c8e-9a2f-000000000001"}`.
- The log output contains none of `Bot Bravo`, `bot.bravo@example.com`, `Buy cheap widgets now` or `cheap-widgets.example.com`.

### TC-010: Visitor whose honeypot is filled sees the normal success state
- **Traces:** AC-01.1, STORY-04, TASK-04.2, FR-10, SDD §7.3
- **Level:** E2E
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (Playwright on Preview for the UI assertions — set the hidden input via `page.evaluate`, assert the status region by role; the Sheet check stays manual until a Sheets check exists)
- **Status:** Ready
- **Preconditions:** Preview deployed with Turnstile always-pass test keys (A-04); Contact section loaded.
- **Test data:** TD-01 visible fields; honeypot `website` set to `https://cheap-widgets.example.com` via DevTools/script

**Steps**
1. Fill name, email and message with TD-01.
2. Set the hidden `website` input to `https://cheap-widgets.example.com`.
3. Wait for the Turnstile widget to issue a token, then click "Submit now".
4. Check the status region and the form fields; then check the test Sheet.

**Expected result**
- The `role="status"` region shows the same green success panel as a genuine submission (per A-03; wording per FR-10 / STORY-06).
- Name, email and message fields are cleared.
- No new row is added to the test Sheet.

### TC-011: Genuine form submission sends an empty `website` field in the payload
- **Traces:** FR-01, STORY-04, TASK-04.1, TASK-01.7, API-01
- **Level:** Component
- **Type:** Positive
- **Priority:** P1
- **Automate:** Yes (Vitest + RTL with `fetch` mocked, STD-TST-01/05/06)
- **Status:** Ready
- **Preconditions:** `Contact` rendered with a stubbed `window.turnstile` that immediately calls `callback("<dummy token>")`; `fetch` mocked to return `200 {"ok":true}`.
- **Test data:** TD-01

**Steps**
1. Type TD-01 into the fields found by label (Name, Email, Message).
2. Click the button with name `/submit/i`.
3. Inspect the request passed to `fetch`.

**Expected result**
- One JSON POST to `/api/contact`.
- Body has `website: ""`, a `submissionId` matching UUID v4, `name`, `email`, `message` from TD-01, and `turnstileToken: "<dummy token>"`.
- No request to `api.web3forms.com`.

### TC-012: Honeypot field is not visible at mobile or desktop widths in either theme
- **Traces:** FR-01, STORY-04, TASK-04.1, NFR-04, SDD §7.6
- **Level:** E2E
- **Type:** NFR
- **Priority:** P1
- **Automate:** Yes (Playwright: `expect(page.locator('input[name="website"]')).not.toBeInViewport()` after scrolling to the form, at each viewport and theme)
- **Status:** Ready
- **Preconditions:** Preview deployed; Contact section reachable via the "Contact" nav link.
- **Test data:** Viewports 375×812 and 1280×800; light and dark theme

**Steps**
1. At 375×812, light theme, scroll to the Contact section and scroll through the whole form.
2. Repeat at 375×812 dark, 1280×800 light, 1280×800 dark.

**Expected result**
- At all four combinations, no field other than the visible name, email and message (and the Turnstile widget) is shown; the `website` input is outside the viewport.
- No horizontal scrollbar appears because of the off-screen input.

### TC-013: Keyboard Tab order never focuses the honeypot
- **Traces:** STORY-04, TASK-04.1, NFR-04, SDD §7.6
- **Level:** E2E
- **Type:** NFR
- **Priority:** P1
- **Automate:** Yes (Playwright keyboard navigation, asserting `document.activeElement` never has `name="website"`)
- **Status:** Ready
- **Preconditions:** Preview; focus placed on the element before the Contact form.
- **Test data:** —

**Steps**
1. Press Tab repeatedly from the element before the form until focus leaves the submit button.
2. Record each focused element.
3. Press Shift+Tab back through the form.

**Expected result**
- Focus moves only through name, email, message, the Turnstile widget (if interactive) and the submit button.
- Focus never lands on the `website` input in either direction.

### TC-014: Honeypot input carries the agreed hiding attributes
- **Traces:** STORY-04, TASK-04.1, SDD ADR-02, SDD §7.6, SDD R-06
- **Level:** Component
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL)
- **Status:** Ready
- **Preconditions:** `Contact` rendered.
- **Test data:** —

**Steps**
1. Query the input with `name="website"`.
2. Read its attributes and its wrapper's class list.

**Expected result**
- The input exists, is `type="text"`, has `tabIndex` `-1` and `autoComplete="off"`.
- The input (or its wrapper) has `aria-hidden="true"`.
- The wrapper is positioned off-screen (`absolute -left-[9999px]`).
- `getByRole('textbox', { name: /website/i })` finds nothing (not exposed to assistive tech).

### TC-015: Screen reader does not announce the honeypot
- **Traces:** STORY-04, TASK-04.1, NFR-04
- **Level:** Manual
- **Type:** NFR
- **Priority:** P2
- **Automate:** No (needs a real screen reader, VoiceOver)
- **Status:** Ready
- **Preconditions:** Preview on macOS Safari with VoiceOver on.
- **Test data:** —

**Steps**
1. Navigate to the Contact form with VoiceOver (VO+Right Arrow) from the "Get in touch" heading to the submit button.
2. Open the VoiceOver Rotor → Form Controls list.

**Expected result**
- VoiceOver reads the name, email and message fields, the Turnstile widget and the submit button, and never reads a "website" field.
- The Rotor's Form Controls list does not include the `website` input.

### TC-016: Chrome autofill leaves the honeypot empty and the genuine submission is stored
- **Traces:** STORY-04, AC-01.1, TASK-04.4, SDD R-06
- **Level:** Manual
- **Type:** Positive
- **Priority:** P1
- **Automate:** No (browser autofill can't be driven reliably by automation)
- **Status:** Ready
- **Preconditions:** Preview; latest stable Chrome with a saved address profile from TD-06 (including the website/URL entry if the browser supports one).
- **Test data:** TD-06 (`Test Visitor Charlie`, `visitor.charlie@example.com`); message "TC-016 autofill test – please ignore"

**Steps**
1. Click the name field and accept Chrome's autofill suggestion.
2. Type the message.
3. In DevTools, read the value of the `website` input.
4. Submit and wait for the status region.
5. Check the test Sheet.

**Expected result**
- The `website` input value is `""` after autofill.
- The success panel is shown.
- The test Sheet has one new row with name `Test Visitor Charlie`, email `visitor.charlie@example.com` and the message.

### TC-017: Safari autofill leaves the honeypot empty and the genuine submission is stored
- **Traces:** STORY-04, AC-01.1, TASK-04.4, SDD R-06
- **Level:** Manual
- **Type:** Positive
- **Priority:** P1
- **Automate:** No (browser autofill can't be driven reliably by automation)
- **Status:** Ready
- **Preconditions:** Preview; latest stable Safari (macOS) with AutoFill using a Contacts card from TD-06.
- **Test data:** TD-06; message "TC-017 autofill test – please ignore"

**Steps**
1. Click the name field and accept Safari's AutoFill suggestion.
2. Type the message.
3. In Web Inspector, read the value of the `website` input.
4. Submit and wait for the status region.
5. Check the test Sheet.

**Expected result**
- The `website` input value is `""` after AutoFill.
- The success panel is shown.
- The test Sheet has one new row with the TD-06 name and email and the message.

### TC-018: Firefox autofill leaves the honeypot empty and the genuine submission is stored
- **Traces:** STORY-04, AC-01.1, TASK-04.4, SDD R-06
- **Level:** Manual
- **Type:** Positive
- **Priority:** P1
- **Automate:** No (browser autofill can't be driven reliably by automation)
- **Status:** Ready
- **Preconditions:** Preview; latest stable Firefox with a saved address from TD-06.
- **Test data:** TD-06; message "TC-018 autofill test – please ignore"

**Steps**
1. Click the name field and accept Firefox's autofill suggestion.
2. Type the message.
3. In DevTools, read the value of the `website` input.
4. Submit and wait for the status region.
5. Check the test Sheet.

**Expected result**
- The `website` input value is `""` after autofill.
- The success panel is shown.
- The test Sheet has one new row with the TD-06 name and email and the message.

### TC-019: Relay call without a secret is rejected and nothing is stored or sent
- **Traces:** STORY-04, FR-03, TASK-04.3, TASK-04.4, API-02, SDD §7.3
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** No (result checked by inspecting the test Sheet and Gmail; scripted manual run, A-06)
- **Status:** Ready
- **Preconditions:** Test relay deployment URL available to the tester (A-04, A-08 — never production); note the test Sheet row count, owner test inbox and Sent folder.
- **Test data:** `{"submission":{"submissionId":"3f6c2a9e-1b7d-4c8e-9a2f-000000000019","submittedAt":"2026-10-20T10:00:00Z","name":"Direct Delta","email":"direct.delta@example.com","message":"Direct relay call without secret"}}` (no `secret` property)

**Steps**
1. POST the body to the test relay `/exec` URL (follow redirects).
2. Record the JSON response.
3. Wait 5 minutes and check the test Sheet, owner test inbox and Sent folder.

**Expected result**
- Response JSON is `{ok:false, code:"UNAUTHORIZED"}`.
- No new row in the test Sheet.
- No owner notification and no auto-reply to `direct.delta@example.com`.

### TC-020: Relay call with a wrong secret sends no email and stores nothing
- **Traces:** STORY-04, FR-03, TASK-04.3, API-02
- **Level:** API
- **Type:** Negative
- **Priority:** P1
- **Automate:** No (result checked by inspecting the test Sheet and Gmail; scripted manual run, A-06)
- **Status:** Ready
- **Preconditions:** As TC-019.
- **Test data:** As TC-019 plus `"secret":"wrong-secret-0000"`; `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000020`

**Steps**
1. POST the body to the test relay URL.
2. Record the JSON response.
3. Wait 5 minutes and check the test Sheet, owner test inbox and Sent folder.

**Expected result**
- Response JSON is `{ok:false, code:"UNAUTHORIZED"}`.
- No new row; no owner notification; no auto-reply.

### TC-021: Relay call with an empty-string secret is rejected
- **Traces:** STORY-04, FR-03, TASK-04.3, API-02, NFR-03
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** No (result checked by inspecting the test Sheet; scripted manual run, A-06)
- **Status:** Ready
- **Preconditions:** As TC-019.
- **Test data:** As TC-019 plus `"secret":""`; `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000021`

**Steps**
1. POST the body to the test relay URL.
2. Record the JSON response and check the test Sheet.

**Expected result**
- Response JSON is `{ok:false, code:"UNAUTHORIZED"}`.
- No new row in the test Sheet.

### TC-022: Relay call with the correct secret is processed
- **Traces:** STORY-04, TASK-04.3, TASK-01.3, API-02
- **Level:** API
- **Type:** Positive
- **Priority:** P1
- **Automate:** No (result checked by inspecting the test Sheet; scripted manual run, A-06)
- **Status:** Ready
- **Preconditions:** As TC-019; the tester has the test deployment's `CONTACT_RELAY_SECRET` (TD-04).
- **Test data:** As TC-019 plus `"secret":"<TD-04 test relay secret>"`; `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000022`, name `Direct Echo`, email `direct.echo@example.com`

**Steps**
1. POST the body to the test relay URL.
2. Record the JSON response and check the test Sheet.

**Expected result**
- Response JSON has `ok:true` and `stored:true`.
- One new row with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000022`, name `Direct Echo`, email `direct.echo@example.com`, in §7.1 column order.

### TC-023: Relay rejection is logged without the secret or the payload
- **Traces:** STORY-04, TASK-04.3, NFR-03, SDD §8 Security
- **Level:** Manual
- **Type:** NFR
- **Priority:** P2
- **Automate:** No (requires inspecting the Apps Script Executions dashboard)
- **Status:** Ready
- **Preconditions:** TC-020 has just been run.
- **Test data:** TC-020 payload (`wrong-secret-0000`, `Direct Delta`, `direct.delta@example.com`)

**Steps**
1. Open the test Apps Script project → Executions, and open the `doPost` execution for TC-020.
2. Read the logged output.

**Expected result**
- The log notes the rejection (unauthorised call).
- The log contains neither `wrong-secret-0000` nor the real secret, nor `Direct Delta`, `direct.delta@example.com` or the message text.

### STORY-07: A visitor can't send the same message twice by accident

### TC-024: Second click while sending does not send a second request
- **Traces:** AC-04.3, FR-12, STORY-07, TASK-07.1
- **Level:** Component
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL; `fetch` mocked with a promise that stays pending)
- **Status:** Ready
- **Preconditions:** `Contact` rendered with a stubbed Turnstile token; `fetch` mocked to never resolve during the test.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01.
2. Click "Submit now".
3. Click the button again immediately (and a third time).
4. Count `fetch` calls to `/api/contact`.

**Expected result**
- `fetch` was called exactly once.

### TC-025: Pressing Enter while sending does not send a second request
- **Traces:** AC-04.3, FR-12, STORY-07, TASK-07.1, SDD §7.2
- **Level:** Component
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL with `user-event`; `fetch` pending)
- **Status:** Ready
- **Preconditions:** As TC-024.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01 and click "Submit now".
2. While sending, focus the email field and press Enter.
3. Count `fetch` calls to `/api/contact`.

**Expected result**
- `fetch` was called exactly once.

### TC-026: Submit button is disabled, busy and labelled "Sending…" while sending
- **Traces:** AC-04.3, FR-12, STORY-07, TASK-07.1, SDD §7.2 (idle → sending), SDD §7.6
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL)
- **Status:** Ready
- **Preconditions:** As TC-024.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01 and click "Submit now".
2. While the request is pending, inspect the submit button.

**Expected result**
- The button has the `disabled` attribute.
- The button has `aria-busy="true"`.
- The button's accessible name reads "Sending…".

### TC-027: Sending-state styling in light and dark themes
- **Traces:** FR-12, STORY-07, TASK-07.1, SDD §7.6, NFR-09
- **Level:** Manual
- **Type:** NFR
- **Priority:** P3
- **Automate:** No (visual check)
- **Status:** Ready
- **Preconditions:** Preview; DevTools custom network throttling with ≥ 5,000 ms latency so the sending state stays visible.
- **Test data:** TD-01

**Steps**
1. In light theme, fill the form with TD-01 and submit.
2. While sending, hover over the button and take a screenshot.
3. Repeat in dark theme.

**Expected result**
- In both themes, the button shows "Sending…" with visibly reduced opacity compared with its idle state.
- The mouse cursor over the button is the not-allowed cursor.
- Text remains readable against the background in both themes.

### TC-028: Submit button is re-enabled after a successful send
- **Traces:** FR-12, STORY-07, TASK-07.1, SDD §7.2 (sending → success)
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL)
- **Status:** Ready
- **Preconditions:** `fetch` mocked to resolve `200 {"ok":true}`.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01 and click "Submit now".
2. Wait for the success status.
3. Inspect the submit button.

**Expected result**
- The button is no longer `disabled`, has no `aria-busy="true"` and reads "Submit now".

### TC-029: Submit button is re-enabled after an error and the input is kept
- **Traces:** FR-12, FR-11, STORY-07, TASK-07.1, SDD §7.2 (sending → error)
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL)
- **Status:** Ready
- **Preconditions:** `fetch` mocked to resolve `502 {"ok":false,"code":"UPSTREAM"}`.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01 and click "Submit now".
2. Wait for the error status.
3. Inspect the submit button and the fields.

**Expected result**
- The button is not `disabled`, has no `aria-busy="true"` and reads "Submit now".
- Name, email and message still contain the TD-01 values.

### TC-030: Retry after an error reuses the same submissionId
- **Traces:** STORY-07, TASK-07.1, SDD §7.1 `submissionId`, SDD §7.2 (error → sending)
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL; `fetch` mocked: first call `502`, second call `200`)
- **Status:** Ready
- **Preconditions:** Turnstile stub issues a new token after each reset.
- **Test data:** TD-01

**Steps**
1. Fill the fields with TD-01 and click "Submit now"; wait for the error.
2. Wait for a new Turnstile token, then click "Submit now" again without editing any field.
3. Compare the two request bodies.

**Expected result**
- Both requests carry the same `submissionId`.
- The second request carries a different `turnstileToken` from the first (widget reset after the attempt, SDD §7.2).

### TC-031: A new form fill after success gets a new UUID v4 submissionId
- **Traces:** STORY-07, TASK-07.1, SDD §7.1, SDD §7.2 (sending → success)
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL; `fetch` mocked to return `200` twice)
- **Status:** Ready
- **Preconditions:** As TC-028.
- **Test data:** TD-01 for the first send; TD-07 (`Test Visitor Foxtrot`, `visitor.foxtrot@example.com`, "Second enquiry") for the second

**Steps**
1. Submit TD-01 and wait for success.
2. Fill TD-07 and submit.
3. Compare the two request bodies.

**Expected result**
- Each `submissionId` matches `^[0-9a-f]{8}-[0-9a-f]{4}-4[0-9a-f]{3}-[89ab][0-9a-f]{3}-[0-9a-f]{12}$`.
- The two `submissionId` values differ.

### TC-032: Retry after the visitor edits a field following an error
- **Traces:** STORY-07, TASK-07.1, SDD §7.1, SDD §7.2
- **Level:** Component
- **Type:** State
- **Priority:** P2
- **Automate:** Yes (Vitest + RTL)
- **Status:** Blocked (Q-06)
- **Preconditions:** `fetch` mocked: first call `502`, second `200`.
- **Test data:** TD-01; after the error, message changed to "Corrected message – TC-032"

**Steps**
1. Submit TD-01 and wait for the error.
2. Edit the message field and submit again.
3. Compare the two request bodies.

**Expected result**
- Per Q-06: either (a) the same `submissionId` is reused (current SDD wording); or (b) a new `submissionId` is generated because the content changed.

### TC-033: Double click on Preview produces one row, one owner email and one auto-reply
- **Traces:** AC-04.3, FR-12, STORY-07, TASK-07.3
- **Level:** E2E
- **Type:** Negative
- **Priority:** P2
- **Automate:** No (needs Sheet and Gmail inspection; scripted manual run per backlog A-05)
- **Status:** Ready
- **Preconditions:** Preview wired to the test relay and test Sheet; Turnstile always-pass keys; DevTools Network tab open.
- **Test data:** TD-08 (`Test Visitor Golf`, `visitor.golf@example.com`, "TC-033 double click – please ignore")

**Steps**
1. Fill the form with TD-08.
2. Double-click "Submit now" quickly.
3. Wait for the success panel, then 5 minutes.
4. Check the Network tab, the test Sheet, the owner test inbox and the Sent folder.

**Expected result**
- Network tab shows exactly one POST to `/api/contact`.
- The test Sheet has exactly one new row for `visitor.golf@example.com` with `ownerNotification = sent` and `autoReply = sent`.
- Exactly one "New portfolio enquiry from Test Visitor Golf" email in the owner test inbox and one "Thanks for getting in touch" email to `visitor.golf@example.com` in the Sent folder.

### TC-034: Relay treats a repeated submissionId as already processed
- **Traces:** STORY-07, AC-04.3, TASK-07.2, API-02, SDD §7.3
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** No (needs Sheet and Gmail inspection; scripted manual run)
- **Status:** Ready
- **Preconditions:** Test relay URL and secret (TD-04); a `submissionId` never used before.
- **Test data:** `{"secret":"<TD-04>","submission":{"submissionId":"3f6c2a9e-1b7d-4c8e-9a2f-000000000034","submittedAt":"2026-10-20T10:00:00Z","name":"Test Visitor Hotel","email":"visitor.hotel@example.com","message":"TC-034 dedupe"}}`

**Steps**
1. POST the body to the test relay URL; record the response.
2. Within 1 minute, POST the identical body again; record the response.
3. Wait 5 minutes and check the test Sheet, owner test inbox and Sent folder.

**Expected result**
- First response: `ok:true`, `stored:true`, no `duplicate:true`.
- Second response: `{ok:true, stored:true, duplicate:true}`.
- Exactly one row with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000034`.
- Exactly one owner notification and one auto-reply for that submission.

### TC-035: Route returns 200 to the visitor when the relay reports a duplicate
- **Traces:** STORY-07, TASK-07.2, API-01, API-02
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** Yes (route-handler test; siteverify mocked to succeed, relay mocked to `{ok:true, stored:true, duplicate:true}`)
- **Status:** Ready
- **Preconditions:** As TC-005.
- **Test data:** TD-01 with `website: ""`, `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000035`

**Steps**
1. Call the route handler with the payload.
2. Inspect the response.

**Expected result**
- Response is `200 {"ok":true}` (not `502`).

### TC-036: Retry after a client timeout, where the first request reached the relay, ends in success with one row
- **Traces:** STORY-07, AC-04.3, TASK-07.3, TASK-07.1, TASK-07.2, SDD §7.2 (15 s timeout)
- **Level:** E2E
- **Type:** State
- **Priority:** P2
- **Automate:** No (needs network throttling and Sheet inspection; scripted manual run)
- **Status:** Ready
- **Preconditions:** Preview wired to the test relay; a way to make the client's 15 s timeout fire after the request has reached the server — e.g. a DevTools custom throttling profile with ≥ 16,000 ms latency (method to be confirmed, Q-08).
- **Test data:** TD-09 (`Test Visitor India`, `visitor.india@example.com`, "TC-036 timeout retry – please ignore")

**Steps**
1. Enable the throttling profile, fill the form with TD-09 and submit.
2. Wait for the error panel (client timeout at 15 s); note the `submissionId` in the request body (Network tab).
3. Check the test Sheet: confirm a row with that `submissionId` exists (if not, the run is invalid — repeat with more latency).
4. Disable throttling, wait for the new Turnstile token and click "Submit now".
5. Wait for the result, then 5 minutes; check the Sheet, owner inbox and Sent folder.

**Expected result**
- The retry request carries the same `submissionId` as the first.
- The retry ends with the green success panel and the form cleared.
- The test Sheet still has exactly one row with that `submissionId`.
- Exactly one owner notification and one auto-reply for TD-09.

### TC-037: Repeat of a submissionId 9 minutes later is still a duplicate
- **Traces:** STORY-07, TASK-07.2, SDD §7.3 (10-minute window)
- **Level:** API
- **Type:** Boundary
- **Priority:** P3
- **Automate:** No (needs a real 9-minute wait against the test relay and Sheet inspection)
- **Status:** Ready
- **Preconditions:** As TC-034.
- **Test data:** As TC-034 with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000037`, email `visitor.juliet@example.com`

**Steps**
1. POST the body to the test relay; note the time.
2. At 9 minutes 0 seconds after step 1, POST the identical body.
3. Check the responses and the test Sheet.

**Expected result**
- Second response has `duplicate:true`.
- Exactly one row with that `submissionId`.

### TC-038: Repeat of a submissionId exactly 10 minutes later
- **Traces:** STORY-07, TASK-07.2, SDD §7.3 (10-minute window)
- **Level:** API
- **Type:** Boundary
- **Priority:** P3
- **Automate:** No (needs a real 10-minute wait against the test relay)
- **Status:** Blocked (Q-05)
- **Preconditions:** As TC-034.
- **Test data:** As TC-034 with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000038`, email `visitor.kilo@example.com`

**Steps**
1. POST the body to the test relay; note the time.
2. At exactly 10 minutes 0 seconds after step 1, POST the identical body.
3. Check the responses and the test Sheet.

**Expected result**
- Per Q-05 (inclusive or exclusive window, and the tolerance accepted for `CacheService` expiry).

### TC-039: Repeat of a submissionId 11 minutes later is processed as a new Submission
- **Traces:** STORY-07, TASK-07.2, SDD §7.3 (10-minute window), SDD §7.3 (auto-reply rate limit)
- **Level:** API
- **Type:** Boundary
- **Priority:** P3
- **Automate:** No (needs a real 11-minute wait against the test relay and Sheet inspection)
- **Status:** Ready
- **Preconditions:** As TC-034.
- **Test data:** As TC-034 with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000039`, email `visitor.lima@example.com`

**Steps**
1. POST the body to the test relay; note the time.
2. At 11 minutes after step 1, POST the identical body.
3. Check the responses and the test Sheet.

**Expected result**
- Second response has `ok:true`, `stored:true` and no `duplicate:true`.
- Two rows with that `submissionId`.
- The second row has `autoReply = skipped` and `error = rate-limited` (same address within 1 hour, SDD §7.3).

### TC-040: Two concurrent requests with the same submissionId produce one row
- **Traces:** STORY-07, TASK-07.2, API-02 (script lock), SDD §7.3
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** No (needs Sheet and Gmail inspection; scripted manual run)
- **Status:** Ready
- **Preconditions:** As TC-034; a client that can send two requests in parallel (e.g. two `curl` commands started together).
- **Test data:** As TC-034 with `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000040`, email `visitor.mike@example.com`

**Steps**
1. Send the identical body to the test relay twice in parallel.
2. Record both responses.
3. Wait 5 minutes and check the Sheet, owner inbox and Sent folder.

**Expected result**
- Both responses have `ok:true`, `stored:true`; exactly one of them has `duplicate:true`.
- Exactly one row with that `submissionId`.
- Exactly one owner notification and one auto-reply.

### TC-041: Two different submissions at the same moment are both stored intact
- **Traces:** STORY-07, TASK-07.2, API-02 (script lock)
- **Level:** API
- **Type:** Positive
- **Priority:** P2
- **Automate:** No (needs Sheet inspection; scripted manual run)
- **Status:** Ready
- **Preconditions:** As TC-040.
- **Test data:** Body A: `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000041`, `Test Visitor November`, `visitor.november@example.com`, "Message A"; Body B: `3f6c2a9e-1b7d-4c8e-9a2f-000000000042`, `Test Visitor Oscar`, `visitor.oscar@example.com`, "Message B"

**Steps**
1. Send body A and body B to the test relay in parallel.
2. Record both responses and check the test Sheet.

**Expected result**
- Both responses have `ok:true`, `stored:true` and no `duplicate:true`.
- Two new rows; each row's `submissionId`, name, email and message belong to the same body (no field from A appears in B's row or vice versa).

### TC-042: Relay lock timeout returns ok:false and stores and sends nothing
- **Traces:** STORY-07, TASK-07.2, API-02
- **Level:** Unit
- **Type:** Negative
- **Priority:** P3
- **Automate:** Yes (Code.gs unit test with mocked Apps Script services; harness to be chosen, Q-08)
- **Status:** Ready
- **Preconditions:** `doPost` loaded with mocks: `LockService.getScriptLock().tryLock(10000)` / `waitLock` fails; `SpreadsheetApp`, `MailApp`, `CacheService` spied; Script Property `CONTACT_RELAY_SECRET` = TD-04.
- **Test data:** Valid relay body with the correct secret, `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000043`

**Steps**
1. Call `doPost` with the body.
2. Inspect the returned JSON and the spies.

**Expected result**
- Returned JSON has `ok:false` (the route maps this to `502`, TASK-07.2).
- `appendRow` was not called; `MailApp.sendEmail` was not called.

### TC-043: Retry after a store failure is processed, not treated as a duplicate
- **Traces:** STORY-07, TASK-07.2, API-02 (processing order), NFR-06
- **Level:** Unit
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (Code.gs unit test with mocked Apps Script services; harness to be chosen, Q-08)
- **Status:** Ready
- **Preconditions:** Mocks: first `appendRow` throws, second succeeds; `CacheService` backed by an in-memory map; `MailApp` spied.
- **Test data:** Valid relay body, `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000044`

**Steps**
1. Call `doPost` with the body (append fails).
2. Call `doPost` again with the identical body.
3. Inspect both responses and the spies.

**Expected result**
- First response: `{ok:false, code:"STORE_FAILED", stored:false}`; no email sent.
- Second response: `ok:true`, `stored:true`, no `duplicate:true` (Expected: per A-07).
- `appendRow` succeeded once; one owner notification and one auto-reply were sent.

### TC-044: Duplicate check runs only after the secret check
- **Traces:** STORY-07, STORY-04, TASK-07.2, TASK-04.3, API-02 (processing order)
- **Level:** Unit
- **Type:** Decision
- **Priority:** P3
- **Automate:** Yes (Code.gs unit test with mocked Apps Script services)
- **Status:** Ready
- **Preconditions:** `CacheService` mock already holds `submissionId` `3f6c2a9e-1b7d-4c8e-9a2f-000000000045` (processed in the last 10 minutes).
- **Test data:** Relay body with that `submissionId` and `"secret":"wrong-secret-0000"`

**Steps**
1. Call `doPost` with the body.
2. Inspect the returned JSON.

**Expected result**
- Returned JSON is `{ok:false, code:"UNAUTHORIZED"}`, not `duplicate:true`.

### TC-045: Same content with a new submissionId after success is stored as a new Submission
- **Traces:** STORY-07, TASK-07.1, TASK-07.2, SDD §7.1, SDD §7.3
- **Level:** E2E
- **Type:** Decision
- **Priority:** P3
- **Automate:** No (needs Sheet inspection; scripted manual run)
- **Status:** Ready
- **Preconditions:** Preview wired to the test relay and test Sheet.
- **Test data:** TD-10 (`Test Visitor Papa`, `visitor.papa@example.com`, "TC-045 same content twice")

**Steps**
1. Submit TD-10 and wait for the success panel.
2. Fill the form again with exactly the same TD-10 values and submit.
3. Check the test Sheet.

**Expected result**
- Both submissions show the success panel.
- Two rows for `visitor.papa@example.com` with different `submissionId` values.
- The second row has `autoReply = skipped` and `error = rate-limited` (SDD §7.3, one auto-reply per address per hour).

### TC-046: Request with a missing or malformed submissionId
- **Traces:** STORY-07, API-01, TASK-07.2
- **Level:** API
- **Type:** Negative
- **Priority:** P2
- **Automate:** Yes (route-handler test with mocked `fetch`)
- **Status:** Blocked (Q-07)
- **Preconditions:** As TC-005.
- **Test data:** (a) TD-01 with `submissionId` removed; (b) TD-01 with `submissionId: "not-a-uuid"`

**Steps**
1. Call the route handler with payload (a), then with payload (b).
2. Inspect each response and the mocked relay calls.

**Expected result**
- Per Q-07 (status and code for each payload, and whether the relay is called).

## 5. Coverage Matrix
| Requirement | Cases | Gap / note |
|---|---|---|
| AC-01.1 (honeypot part) | TC-001, TC-002, TC-003, TC-004, TC-010, TC-016–TC-018 | Bot-check part is STORY-05 (out of scope) |
| AC-02.3 (honeypot rejection → no auto-reply) | TC-001 | Bot-check rejection is STORY-05 |
| STORY-04 AC-2 (relay without secret) | TC-019, TC-020, TC-021, TC-022, TC-044 | |
| STORY-04 AC-3 (autofill keeps honeypot empty) | TC-016, TC-017, TC-018 | |
| TASK-04.1 AC-1/2/3 | TC-012, TC-013, TC-015 (+ TC-014 attributes) | |
| TASK-04.2 AC-1/2/3 | TC-001/TC-002, TC-002, TC-009 | |
| TASK-04.3 AC-1/2/3 | TC-019, TC-020, TC-022 (+ TC-021, TC-023) | |
| TASK-04.4 AC-1/2/3 | TC-001, TC-019, TC-016–TC-018 | |
| AC-04.3 | TC-024, TC-025, TC-026, TC-033, TC-034, TC-036, TC-040 | |
| STORY-07 AC-2 (retry with same id → no second row, visitor sees success) | TC-030, TC-034, TC-035, TC-036 | |
| TASK-07.1 AC-1/2/3 | TC-024, TC-026, TC-030/TC-031 | TC-032 Blocked (Q-06) |
| TASK-07.2 AC-1/2 | TC-034, TC-041 (+ TC-037–TC-040, TC-042–TC-044) | TC-038 Blocked (Q-05) |
| TASK-07.3 AC-1/2 | TC-033, TC-036 | |
| FR-01 | TC-001–TC-016 | |
| FR-03 | TC-001, TC-002, TC-019–TC-021 | |
| FR-12 | TC-024–TC-031, TC-033–TC-045 | |
| NFR-03 (secrets) | TC-021, TC-023 | Bundle/env checks are STORY-01 (TASK-01.4), out of scope |
| NFR-04 (a11y) | TC-013, TC-014, TC-015, TC-026 | |
| NFR-09 (theme) | TC-012, TC-027 | |
| SDD §7.2 transitions: idle→sending, sending→success, sending→error, error→sending, success→idle (new id) | TC-026, TC-028, TC-029, TC-030, TC-031 | idle→invalid and invalid→idle belong to STORY-08 |
| SDD §7.3 honeypot rule | TC-001–TC-008 | TC-006 (Q-01), TC-007 (Q-02), TC-008 (Q-03) Blocked |
| SDD §7.3 dedupe rule (10 min) | TC-034, TC-037, TC-038, TC-039, TC-040, TC-045 | Boundaries 9 / 10 / 11 min |
| API-02 errors `UNAUTHORIZED`, lock timeout, `STORE_FAILED` retry, `duplicate` | TC-019–TC-021, TC-042, TC-043, TC-034 | `BAD_REQUEST` and `STORE_FAILED` themselves are STORY-01 |
| BRD `RULE-` / `TR-` | — | None exist in the BRD (SDD §3); SDD §7.2/§7.3 used instead |

## 6. Test Data Sets
All data is synthetic. Email addresses use `@example.com`; delivery to real external inboxes is STORY-03 scope, so email checks here use the owner test inbox and the test relay account's Gmail Sent folder (A-05).

| Set | Content |
|---|---|
| TD-01 | Genuine visitor: name `Test Visitor Alpha`, email `visitor.alpha@example.com`, message `TC test enquiry – please ignore`, `website: ""` |
| TD-02 | Bot payload: name `Bot Bravo`, email `bot.bravo@example.com`, message `Buy cheap widgets now`, `website: "https://cheap-widgets.example.com"` |
| TD-03 | `submissionId` values: `3f6c2a9e-1b7d-4c8e-9a2f-0000000000NN` (valid UUID v4 form; `NN` unique per case, shown in each case's test data) |
| TD-04 | Test relay secret: the `CONTACT_RELAY_SECRET` Script Property of the **test** deployment (never production, never written into this document); wrong value `wrong-secret-0000` |
| TD-05 | Cloudflare Turnstile published test keys on Preview/local (always-pass, always-fail) and the dummy token they produce (SDD §9, backlog A-07) |
| TD-06 | Browser autofill profile: `Test Visitor Charlie`, `visitor.charlie@example.com`, phone `+44 20 7946 0000` (Ofcom drama range), website `https://charlie.example.com` where the browser supports it |
| TD-07…TD-10 | `Test Visitor Foxtrot` / `Golf` / `India` / `Papa` at `visitor.<name>@example.com` |
| Environments | Vercel Preview + test Apps Script deployment bound to the test Sheet; owner test inbox = `OWNER_EMAIL` of the test deployment (A-04) |

## 7. Assumptions
| ID | Assumption | Affects cases |
|---|---|---|
| A-01 | No test plan exists. MoSCoW is the risk proxy: STORY-04 (Must) cases are P1 unless low-impact (P2); STORY-07 (Should) cases are P2, with long-wait boundaries and edge decisions at P3. | All priorities |
| A-02 | Cases target the draft SDD v0.1 design (ADR-01 Option 2: Route Handler + Apps Script relay; ADR-02: Turnstile + honeypot), which isn't implemented yet. If ADR-01 falls back to Option 4 (Apps Script only), the API-level route cases (TC-002–TC-009, TC-035, TC-046) must be rewritten. | API cases |
| A-03 | Honeypot hits are silently dropped with `200 {ok:true}` and the visitor sees normal success (SDD A-07, backlog A-09; owner confirmation pending as BRD Q-09 / SDD Q-08 / backlog Q-12). | TC-001–TC-004, TC-010 |
| A-04 | Test environment: Vercel Preview with Turnstile always-pass test keys, wired to a test Apps Script deployment, test Sheet and owner test inbox (backlog A-07, TASK-01.4). The tester can obtain the test relay URL and secret. | TC-001, TC-010, TC-016–TC-023, TC-033–TC-041, TC-045 |
| A-05 | `MailApp` emails sent by the test relay appear in that Google account's Gmail Sent folder, so "no auto-reply sent" can be checked there for `@example.com` recipients. | TC-001, TC-019, TC-020, TC-033, TC-034, TC-036, TC-040 |
| A-06 | No test tooling exists yet (STD-TST-01..07 `Proposed`, backlog Q-07). `Automate: Yes` marks candidates for Vitest + RTL (Component), route-handler tests with mocked `fetch` (API), Playwright (E2E) and a Code.gs harness (Unit). Until tooling is adopted, every case runs as a scripted manual run. | All `Automate: Yes` cases |
| A-07 | The relay caches a `submissionId` only after processing completes (API-02 processing order lists "cache `submissionId`" last), so a failed append doesn't block a retry. | TC-043 |
| A-08 | Direct relay calls (TC-019–TC-023, TC-034, TC-037–TC-041) are made only against the test deployment. | Relay cases |

## 8. Open Questions
| ID | Question | Recommendation | Blocks cases |
|---|---|---|---|
| Q-01 | Is a whitespace-only honeypot value (`"   "`) "filled" (drop) or "empty" (continue)? The SDD says "non-empty" and COMP-03 trims other fields. | Trim before checking, so whitespace-only counts as empty (fewer false positives; bots that send only spaces still face Turnstile). | TC-006 |
| Q-02 | What happens if the request has no `website` property at all? | Treat a missing property as empty and continue to the Turnstile check. | TC-007 |
| Q-03 | Which check runs first when the honeypot is filled **and** fields are invalid? SDD FLOW-01 shows validation before the honeypot; §7.3 doesn't say. | Size guard → honeypot → validation → Turnstile, so a bot always gets the silent `200` and learns nothing from `400 VALIDATION`. | TC-008 |
| Q-04 | Confirm the silent drop (`200 {ok:true}`, success shown) for honeypot hits (BRD Q-09 / SDD Q-08 / backlog Q-12). | Confirm silent drop. | None blocked; TC-001–TC-004, TC-010 assume it (A-03) |
| Q-05 | Is the 10-minute dedupe window inclusive at exactly 600 s, and what tolerance is acceptable given `CacheService` expiry is best-effort? | Don't test the exact edge; assert duplicate at ≤ 9 min and new at ≥ 11 min, and withdraw TC-038. | TC-038 |
| Q-06 | If the visitor edits a field after an error and retries, should the `submissionId` stay the same? If the first attempt was actually stored, the relay will report a duplicate and the edit is silently lost. | Generate a new `submissionId` when any field changes after an error; keep it only for unchanged retries. | TC-032 |
| Q-07 | What should API-01 return for a missing or non-UUID `submissionId`? The SDD doesn't list it as validated. | `400 BAD_REQUEST`, relay not called. | TC-046 |
| Q-08 | Which test tooling and environment access will exist: Vitest + RTL, Playwright, a Code.gs harness (e.g. mocked Apps Script globals), the test relay URL and secret for testers, and an agreed way to force a client timeout after the request reaches the server? | Adopt STD Q-06 option (a); share the test relay URL/secret with the tester via a password manager; use a DevTools custom latency profile for TC-036. | None blocked; affects `Automate` and TC-036, TC-042–TC-044 |
| Q-09 | Retries reuse `submissionId` as the siteverify `idempotency_key` but send a **new** Turnstile token. Does Cloudflare accept a different token under the same idempotency key? If not, every retry after an error would fail with `403`. | Confirm in the TASK-05.1 spike; if unsupported, use a per-attempt key (e.g. `submissionId` + attempt number). | None blocked; risk to TC-036 |
