# Solution Design Document: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | SDD-PORT-27 |
| Project | my-portfolio (`sample-portfolio`, Next.js) |
| Version | 0.1 (Draft) |
| Status | Draft — pending review |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed by Kashaf B. |
| Traces to | BRD-PORT-27 v0.1 (Draft — not approved; see A-01) |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (draft) | Initial draft from BRD-PORT-27 v0.1 |

**Approvals** (fill in at review; once approved, IDs in this SDD are permanent)

| Name | Role | Decision (Approved / Changes requested) | Date |
|---|---|---|---|
| Kashaf B. | Owner / Tech lead | Pending | |

## 2. Overview

### 2.1 Summary
The contact form in `app/components/Contact.jsx` stops posting straight to Web3Forms. Instead it posts to a new Next.js Route Handler (`POST /api/contact`) running as a free Vercel serverless function. The handler validates the input, checks a honeypot field and verifies a Cloudflare Turnstile token on the server. Only submissions that pass are forwarded to a small Google Apps Script web app attached to a Google Sheet owned by Kashaf B. The script appends the row (the durable record), emails the owner and sends the visitor an auto-reply from the owner's Gmail account. The form gets explicit idle, sending, success and error states, field-level validation, an accessible status region, a privacy note and, if approved, an optional phone field. Every component runs on a free tier (NFR-01). All of the main decisions are **Proposed** and wait for the owner's confirmation (§6).

### 2.2 Goals
- Stop automated submissions before any email is sent, any row is stored or any auto-reply goes out, without showing a puzzle to typical visitors (BR-01).
- Send every accepted submission an immediate acknowledgement that promises a reply within 2 business days (BR-02).
- Keep every accepted submission in a store the owner can sort, filter and export, independent of the inbox (BR-03).
- Give visitors clear, accessible success and error feedback, including for network failures and double clicks (BR-04).
- Keep running cost at zero with no paid backend (BR-05).
- Optionally capture a phone number (BR-06, conditional on BRD Q-05; see Q-06 below).

### 2.3 Non-goals
From BRD §5.2 (Out of Scope):
- Any paid backend, database server or paid SaaS plan.
- An admin UI inside the portfolio for viewing submissions. The owner uses the Google Sheets UI instead.
- CRM integration, lead scoring or automated routing.
- Changes to Header, About, Services, Work, Footer or Navbar, including the empty social links in `Footer.jsx`.
- Multi-language form or auto-reply.

## 3. Requirements Baseline

Source: `BRD-PORT-27-contact-form-spam-autoreply-storage.md` v0.1 (Draft). The BRD has **no Domain Model section and no `TR-`/`RULE-` IDs**. The only business entity it names is the contact-form **submission**, which this design calls `Submission` (A-02). Rule-like FRs (FR-03, FR-04, FR-15) are treated as rules with explicit enforcement points in §7.3.

**Design drivers**
- **NFR-01 / BR-05: zero cost, no paid backend.** Rules out paid Web3Forms features (BRD R-01), paid email APIs and always-on servers. A free Vercel function is allowed only if BRD Q-04 says so (A-03).
- **FR-04 / AC-01.3: server-side token verification.** Something we control (or the provider) must check the bot-check token. Client-only checks don't count.
- **FR-03 / FR-15 / BRD R-02: no auto-reply or storage for rejected submissions.** The auto-reply must only run after verification, otherwise the form can be used to bomb arbitrary addresses with email.
- **NFR-02: no visible challenge for most visitors.** This favours a managed or invisible captcha.
- **NFR-07: deliverability.** The auto-reply must come from an authenticated sender. The site has no confirmed custom domain (Q-04), which favours sending from the owner's Gmail.
- **NFR-03: secrets.** No keys in the repo. Today `Contact.jsx` hard-codes the `access_key` placeholder.
- **NFR-06: reliability.** Owner notification, storage and auto-reply must all happen, and a failure in any one must be visible to the owner.
- **Existing stack:** Next.js 15.5 App Router, React 19, Tailwind 4, `motion`, presumed hosting on Vercel.

## 4. Current Architecture

- **Stack:** Next.js `15.5.2` (App Router, Turbopack), React `19.1.0`, Tailwind CSS 4 via `@tailwindcss/postcss`, `motion` 12 for animations (`package.json`). JavaScript only, with the path alias `@/*` → `./*` (`jsconfig.json`). There is no test framework and no `docs/` folder.
- **Structure:** a single page. `app/page.js` is a `'use client'` component that renders `Navbar`, `Header`, `About`, `Services`, `Work`, `Contact` and `Footer` from `app/components/`. Dark mode toggles the `.dark` class on `<html>`. Theme tokens `darkTheme`, `darkHover` and `lightHover` are defined in `app/globals.css` (`@theme`, `@custom-variant dark`).
- **Contact form (`app/components/Contact.jsx`):** an uncontrolled `<motion.form>` with `name` (text), `email` (type=email) and `message` (textarea), all using native `required`. `onSubmit` builds `FormData`, appends `access_key` (the placeholder `"YOUR_ACCESS_KEY_HERE"`) and `fetch`es `https://api.web3forms.com/submit` straight from the browser. It shows a plain `<p>{result}</p>` with "Sending....", "Form Submitted Successfully" or `data.message`. There is no `try/catch`, so a network error leaves the message stuck on "Sending....". The button is never disabled. There is no spam protection and no auto-reply.
- **Server code / data / auth:** none. There are no API routes, no database and no `process.env` usage anywhere in `app/`. `next.config.mjs` is empty, so the app is not a static export and Route Handlers are supported.
- **Config / secrets:** `.gitignore` already ignores `.env` and `.env*.local`.
- **Hosting:** `README.md` (the create-next-app default) points to Vercel. There is no `vercel.json` and no CI workflow. The production hosting and the way the Web3Forms key is supplied are unconfirmed (BRD A-01, Q-08).
- **Owner contact:** the owner's Gmail address is shown in `app/components/Footer.jsx`.

## 5. Architecture Overview (High-Level Design)

### 5.1 Context / Container Diagram

```mermaid
flowchart LR
    Visitor[Visitor browser] -->|loads page + Turnstile widget| Site[Next.js site on Vercel<br/>COMP-01 ContactForm]
    Site -->|widget script, token| TS[(Cloudflare Turnstile)]
    Site -->|POST /api/contact<br/>API-01| Route[COMP-02 Contact Route Handler<br/>Vercel function]
    Route -->|siteverify API-03| TS
    Route -->|POST + shared secret<br/>API-02| GAS[COMP-04 Submission Relay<br/>Google Apps Script web app]
    GAS -->|appendRow| Sheet[(COMP-05 Submissions Sheet<br/>Google Sheets)]
    GAS -->|MailApp: owner notification| Owner[Owner Gmail inbox]
    GAS -->|MailApp: auto-reply| VisitorMail[Visitor inbox]
    Owner -.->|browse / filter / export| Sheet
```

Web3Forms is no longer used by the form (ADR-01).

### 5.2 Components

| ID | Component | Responsibility | Technology | New / Modified / Existing | Location | Traces to |
|---|---|---|---|---|---|---|
| COMP-01 | ContactForm | Renders the fields (plus optional phone), honeypot, Turnstile widget and privacy note. Validates on the client, manages form status (idle/sending/success/error), disables submit while sending, announces status, keeps input on error, and calls API-01. | React 19 client component, Tailwind, `motion` | Modified | `app/components/Contact.jsx` | FR-01, FR-02, FR-10–FR-14, NFR-02, NFR-04, NFR-05, NFR-08, NFR-09 |
| COMP-02 | Contact Route Handler | Server gate. Enforces size limits, runs shared validation and the honeypot check, verifies the Turnstile token (API-03), forwards accepted submissions to COMP-04 (API-02) and maps outcomes to HTTP responses. | Next.js Route Handler (Node.js runtime) on Vercel Hobby | New | `app/api/contact/route.js` | FR-01, FR-03, FR-04, FR-15, NFR-03, NFR-06 |
| COMP-03 | Submission validation module | Single source of field rules (required fields, lengths, email and phone format) used by COMP-01 and COMP-02. Pure functions. | Plain JS module | New | `app/lib/contact/validation.js` | FR-13, FR-14, FR-15 |
| COMP-04 | Submission Relay | Authenticates the caller with a shared secret, de-duplicates by `submissionId`, appends the `Submission` row, sends the owner notification and the auto-reply, and records each step's outcome on the row. | Google Apps Script web app (container-bound to COMP-05), `MailApp`, `CacheService` | New (outside Vercel; source kept in repo) | Source: `integrations/apps-script/Code.gs`, deployed to the owner's Google account | FR-05–FR-09, FR-15, NFR-06, NFR-07 |
| COMP-05 | Submissions Sheet | Durable store of `Submission` rows, private to the owner. Sort, filter and CSV export come from the Sheets UI. | Google Sheets (owner's account) | New | Owner's Google Drive | FR-08, FR-09, NFR-05 |
| COMP-06 | Retention job | Monthly time-driven trigger that deletes rows older than the retention period (default 24 months, BRD Q-07). | Apps Script time-driven trigger | New, conditional on Q-07 | `integrations/apps-script/Code.gs` (`purgeOldSubmissions`) | NFR-05, BRD §11 retention |

## 6. Key Design Decisions (ADRs)

### ADR-01: Process submissions through a Vercel Route Handler and a Google Apps Script relay; retire Web3Forms
- **Status:** Proposed (see A-03, A-05, Q-01, Q-02)
- **Context:** The form needs server-side token verification (FR-04), storage outside the inbox (FR-08), an auto-reply (FR-05) and owner notification (FR-07), all at zero cost (NFR-01). As far as we know, Web3Forms' autoresponder and submission storage are paid-plan features (BRD R-01, unverified, Q-02). There is no backend today.
- **Options considered:**
  1. **Keep Web3Forms and turn on its spam features (client → Web3Forms).** *Pros:* smallest code change and no new services. *Cons:* the autoresponder, and possibly storage, appear to need a paid plan, which conflicts with NFR-01. We have no control over the order of verification and auto-reply. The access key stays in client code.
  2. **Route Handler + Google Apps Script relay + Google Sheet (recommended).** *Pros:* free (Vercel Hobby, Apps Script consumer quotas, Sheets). Verification and validation live in repo code with proper HTTP status codes for the UI (FR-11). Mail is sent from the owner's Gmail, which handles SPF/DKIM (NFR-07) without a custom domain. The Sheet gives sort, filter and export for free (FR-09). No new npm dependencies. *Cons:* adds two pieces outside the repo's runtime (an Apps Script project and a Sheet) that must be deployed by hand. Gmail sending quota is about 100 recipients a day, which is about 50 submissions a day at 2 emails each. There is an extra network hop.
  3. **Route Handler that writes to Sheets with a Google service account (`googleapis`) and sends mail through a transactional email API (Resend or Brevo free tier) or Gmail SMTP (`nodemailer` + app password).** *Pros:* everything runs in one codebase. *Cons:* adds two npm dependencies and two or three credentials. Transactional email APIs need a verified custom domain to email arbitrary recipients well (Q-04). Gmail SMTP needs an app password, which means 2FA plus a long-lived credential on Vercel.
  4. **Apps Script only (client → Apps Script, which also verifies Turnstile).** *Pros:* no Vercel function, so BRD Q-04 doesn't matter. *Cons:* Apps Script web apps always return HTTP 200 through a redirect and have CORS quirks, so error reporting to the UI is weaker. The public endpoint URL ends up in client code. Validation lives outside the repo's runtime.
- **Decision:** Option 2. If the owner says no to a serverless function (BRD Q-04), fall back to Option 4.
- **Consequences:** The Web3Forms call and `access_key` are removed from `Contact.jsx`, which closes BRD Q-08. The owner deploys the Apps Script once and pastes its URL and shared secret into Vercel env vars (§9). Apps Script source is version-controlled in `integrations/apps-script/` but deployed by hand (clasp is optional and not adopted).

### ADR-02: Bot check = Cloudflare Turnstile (managed mode) + honeypot field
- **Status:** Proposed (see A-04, Q-03; BRD Q-02)
- **Context:** FR-01, FR-02, FR-04, NFR-02, NFR-04, NFR-08, NFR-01.
- **Options considered:**
  1. **Cloudflare Turnstile, managed mode, plus a honeypot (recommended).** *Pros:* free with no request cap. Usually invisible, and an interactive check appears only for suspicious clients (FR-02). No image puzzles. Server-side `siteverify` API. Privacy-friendly. The widget loads from a script tag, so no npm package is needed. *Cons:* adds a third-party script and needs a Cloudflare account (free).
  2. **hCaptcha (free) plus a honeypot.** *Pros:* this is Web3Forms' native free option. *Cons:* the free tier shows image challenges more often, which conflicts with NFR-02.
  3. **Google reCAPTCHA v3 (score-based).** *Pros:* invisible. *Cons:* we would need to pick a score threshold, it has no fallback challenge on its own (weak on FR-02), it sends visitor data to Google, and recent free-tier caps apply.
- **Decision:** Option 1. The widget renders explicitly into a container in COMP-01. The script `https://challenges.cloudflare.com/turnstile/v0/api.js` is loaded with `next/script` using `strategy="lazyOnload"` (NFR-08). The honeypot is a visually hidden text input named `website` with `tabIndex={-1}`, `autoComplete="off"` and `aria-hidden="true"`.
- **Consequences:** Needs `NEXT_PUBLIC_TURNSTILE_SITE_KEY` (public by design) and `TURNSTILE_SECRET_KEY` (server only). Tokens are single-use and expire after 300 s, so COMP-01 must reset the widget after every attempt.

### ADR-03: Submission store = Google Sheet owned by the site owner
- **Status:** Proposed (see A-05, Q-01; BRD Q-03)
- **Context:** FR-08, FR-09, NFR-01, NFR-05, out-of-scope admin UI.
- **Options considered:**
  1. **Google Sheet (recommended).** *Pros:* free and familiar. Sort, filter and CSV export are built in (FR-09). Access is limited to the owner's Google account (NFR-05). It also hosts COMP-04. *Cons:* not a real database (no constraints, about 10M-cell limit, far beyond need). Google is the data processor (privacy note, NFR-05).
  2. **Supabase free tier.** *Pros:* real Postgres with a table UI and export. *Cons:* free projects pause after inactivity, which hurts NFR-06 for a low-traffic site. Needs an SDK and keys. More than this problem needs.
  3. **Firebase Firestore (Spark).** *Pros:* free. *Cons:* the console has no CSV export or sorting, so FR-09 would need extra work. Needs an SDK.
- **Decision:** Option 1.
- **Consequences:** The schema is enforced by COMP-04 (header row plus fixed column order, §7.1), not by the store. Retention is handled by COMP-06.

### ADR-04: Send owner notification and auto-reply from the owner's Gmail via Apps Script `MailApp`
- **Status:** Proposed (see A-06, Q-04)
- **Context:** FR-05, FR-06, FR-07, NFR-01, NFR-07. There is no evidence of a custom domain.
- **Options considered:**
  1. **`MailApp` from the owner's Gmail (recommended).** *Pros:* free, already authenticated by Google (SPF/DKIM/DMARC aligned for the Gmail address), so visitor replies reach the owner naturally (AC-02.2). No new credentials. *Cons:* limit of about 100 recipients a day on a consumer account. The From address is the personal Gmail.
  2. **Resend free tier (3,000/month).** *Pros:* good API and deliverability. *Cons:* needs a verified custom domain to send to arbitrary visitors. Adds an npm dependency and an API key.
  3. **Brevo free tier (300/day).** *Pros:* higher daily quota. *Cons:* a single-sender Gmail From address fails DMARC alignment, which hurts NFR-07 without a custom domain.
- **Decision:** Option 1. If the owner has a custom domain and expects more than about 50 submissions a day, revisit with Option 2 in a new ADR.
- **Consequences:** The quota is shared with any other Apps Script mail the owner sends. Spam must be stopped before COMP-04 (ADR-02) so bots don't use up the quota (BRD R-05).

## 7. Detailed Design (Low-Level Design)

### 7.1 Data Model

The BRD has no Domain Model. The single entity is the contact-form **Submission** (BRD §11, FR-08). It is stored as one row per accepted `Submission` in COMP-05, on a tab named `Submissions`.

```mermaid
erDiagram
    Submission {
        string submissionId PK
        datetime submittedAt
        string name
        string email
        string phone "optional, FR-14"
        string message
        string ownerNotification "sent | failed"
        string autoReply "sent | failed | skipped"
        string error "last failure detail, optional"
    }
```

| Entity | Field | Type | Constraints / Notes | Traces to |
|---|---|---|---|---|
| Submission | `submissionId` | string (UUID v4) | Generated by COMP-01 (`crypto.randomUUID()`) once per form fill and reused on retries. Used for de-duplication in COMP-04. | FR-12, AC-04.3 (Inferred) |
| Submission | `submittedAt` | ISO-8601 UTC timestamp | Set by COMP-02 on receipt (server clock, not client). | FR-08, AC-03.1 |
| Submission | `name` | string | Required, trimmed, 1–100 chars. | FR-08, FR-13 |
| Submission | `email` | string | Required, trimmed, ≤ 254 chars, matches a pragmatic email pattern (COMP-03). Lower-cased for dedupe and rate checks only. The stored value is as entered. | FR-08, FR-13, FR-15 |
| Submission | `phone` | string, optional | Empty or 6–30 chars matching `^\+?[0-9 ().-]{6,30}$` (lenient international format, BRD A-06). Present only if Q-06 approves FR-14. | FR-14, AC-05.1, AC-05.2 |
| Submission | `message` | string | Required, trimmed, 1–5,000 chars. Stored as plain text. A leading `=`, `+`, `-` or `@` is prefixed with `'` to prevent spreadsheet formula injection (also applies to `name`). | FR-08 |
| Submission | `ownerNotification` | enum `sent` \| `failed` | Written by COMP-04 after the owner email attempt. | FR-07, NFR-06 |
| Submission | `autoReply` | enum `sent` \| `failed` \| `skipped` | `skipped` only if the email fails the server-side re-check. | FR-05, FR-15, NFR-06 |
| Submission | `error` | string, optional | Short failure reason, so failures are visible to the owner in the sheet. | NFR-06 |

Not stored: Turnstile token or result, honeypot value, IP address (BRD §11: "bot-check result not stored long term"). Rejected submissions are never stored (FR-03).

**Retention:** COMP-06 runs monthly and deletes rows where `submittedAt` is older than `RETENTION_MONTHS` (Script Property, default 24, BRD Q-07 / Q-05 below). There are no migrations. The owner creates the Sheet with the header row in the order above.

### 7.2 State Management

The BRD defines no entity lifecycle and no `TR-` IDs. A `Submission` has no business states. It is either stored or never created. Two technical status sets exist:

**ContactForm status (COMP-01, React `useState`).** These are UI states only:

```mermaid
stateDiagram-v2
    [*] --> idle
    idle --> invalid: submit with field errors (COMP-03)
    invalid --> idle: user edits field
    idle --> sending: submit, client validation passes
    sending --> success: API-01 200
    sending --> error: API-01 4xx/5xx or network failure or timeout
    error --> sending: retry (new Turnstile token, same submissionId)
    success --> idle: user edits form again
```

| Transition | Triggered by | Enforced in | Side effects |
|---|---|---|---|
| idle → sending | Submit button | COMP-01 `onSubmit` | Button `disabled` + `aria-busy`, label "Sending…" (FR-12) |
| sending → success | API-01 200 | COMP-01 | Form reset, new `submissionId`, Turnstile reset, success message (FR-10) |
| sending → error | API-01 non-200, `fetch` throws, or 15 s `AbortController` timeout | COMP-01 | Fields kept, Turnstile reset, error message with mailto fallback (FR-11) |

**Per-step outcome fields** (`ownerNotification`, `autoReply`) are written once by COMP-04 (§7.1). They are not edited later.

### 7.3 Business Rule Enforcement

The BRD has no `RULE-` IDs. The rule-like requirements below are enforced as follows.

| Rule (BRD ID) | Enforced in (COMP) | Mechanism | On violation |
|---|---|---|---|
| Honeypot must be empty (FR-01, AC-01.1) | COMP-02 | `website` field non-empty → stop before any downstream call | Respond `200 {ok:true}` (silent drop, BRD Q-09 default; A-07). Log `rejected:honeypot`. Nothing stored or sent. |
| Valid Turnstile token required (FR-01, FR-04, AC-01.3) | COMP-02 via API-03 | Server-side `siteverify` with `TURNSTILE_SECRET_KEY`. Require `success === true` and `hostname` in the allow-list (`ALLOWED_HOSTNAMES`). Missing token = fail. | `403 {code:"BOT_CHECK_FAILED"}`. Nothing stored or sent. Log `rejected:turnstile` with error codes. |
| No email, storage or auto-reply for rejected submissions (FR-03, AC-02.3) | COMP-02 | COMP-04 is only called after validation, honeypot and Turnstile all pass. COMP-04 also rejects calls without `CONTACT_RELAY_SECRET`, so it can't be reached directly. | Rejected requests never reach COMP-04. A direct call to COMP-04 without the secret gets `{ok:false, code:"UNAUTHORIZED"}` and nothing happens. |
| Required fields and formats (FR-13, AC-04.4) | COMP-03, called by COMP-01 (UX) **and** COMP-02 (authoritative) | Pure `validateSubmission(input) → {valid, errors: {field: message}}` | Client: inline field errors, focus moves to the first invalid field. Server: `400 {code:"VALIDATION", fields}`. |
| No auto-reply to an invalid address or failed submission (FR-15) | COMP-02 (format) + COMP-04 (order) | COMP-04 sends the auto-reply only after the row append succeeds, and re-checks the email pattern | Append fails → no emails, error returned to COMP-02 (→ 502). Email fails re-check → `autoReply = skipped`. |
| No duplicate submissions (FR-12, AC-04.3) | COMP-01 (primary), COMP-04 (backstop) | Button disabled while `sending`. COMP-04 keeps `submissionId` in `CacheService` for 10 min and treats a repeat as an already-processed success. | Duplicate is ignored and `{ok:true, duplicate:true}` is returned. |
| Payload size (Inferred, abuse guard) | COMP-02 | Reject `content-length` > 16 KB before parsing JSON | `413 {code:"TOO_LARGE"}` |
| Auto-reply rate per recipient (BRD R-02 mitigation; Inferred) | COMP-04 | `CacheService` key `ar:<lowercased email>` with 1 h TTL. At most one auto-reply per address per hour. The row is still stored and the owner still notified. | `autoReply = skipped`, `error = "rate-limited"` |

### 7.4 Interfaces

#### API-01: Submit contact form
- **Type / operation:** `POST /api/contact` (Next.js Route Handler, `export async function POST(request)`, `export const runtime = 'nodejs'`)
- **Caller → provider:** COMP-01 → COMP-02 (same origin, so no CORS)
- **Auth:** none (public). Protected by the Turnstile token and honeypot.
- **Request:** `Content-Type: application/json`
  ```json
  {
    "submissionId": "uuid",
    "name": "string",
    "email": "string",
    "phone": "string | omitted",
    "message": "string",
    "website": "string (honeypot, expected empty)",
    "turnstileToken": "string"
  }
  ```
- **Response (success):** `200 {"ok": true}`
- **Errors:**

  | Case | Status / code | User-facing behaviour (COMP-01) |
  |---|---|---|
  | Malformed JSON / missing body | `400 BAD_REQUEST` | Generic error + mailto fallback |
  | Field validation fails | `400 VALIDATION` + `fields: {name?, email?, phone?, message?}` | Inline field messages, focus on first invalid field |
  | Bot check failed / missing / expired token | `403 BOT_CHECK_FAILED` | "We couldn't verify you're human. Please try again." Widget reset. |
  | Payload too large | `413 TOO_LARGE` | "Your message is too long." |
  | Turnstile unreachable | `503 VERIFY_UNAVAILABLE` | Generic error + retry + mailto fallback |
  | Relay (COMP-04) unreachable, `ok:false`, or row append failed | `502 UPSTREAM` | Generic error + retry + mailto fallback, data kept |
  | Unexpected | `500 INTERNAL` | Same as 502 |
  | Network failure / 15 s timeout (client-side) | — | "Couldn't reach the server. Check your connection and try again, or email me directly." |
- **Partial success:** if the row was stored but either email failed, COMP-02 still returns `200`. The enquiry is recorded and the failure shows up in the sheet (NFR-06, A-08).
- **Traces to:** FR-01, FR-03, FR-04, FR-10–FR-15, AC-01.1, AC-01.3, AC-04.1–AC-04.4

#### API-02: Relay submission to Apps Script
- **Type / operation:** `POST {CONTACT_RELAY_URL}` (Apps Script web app `doPost(e)`, deployed with *Execute as: Me*, *Who has access: Anyone*)
- **Caller → provider:** COMP-02 → COMP-04
- **Auth:** shared secret `CONTACT_RELAY_SECRET` in the JSON body. Apps Script can't read custom headers. It is compared against the Script Property of the same name.
- **Request:** `Content-Type: application/json`, body `{secret, submission: {submissionId, submittedAt, name, email, phone?, message}}`
- **Response:** Apps Script answers with a 302 to `script.googleusercontent.com`. `fetch` follows it (`redirect: 'follow'`, the default) and reads JSON: `{ok: boolean, code?: "UNAUTHORIZED"|"BAD_REQUEST"|"STORE_FAILED", stored: boolean, ownerNotification: "sent"|"failed", autoReply: "sent"|"failed"|"skipped", duplicate?: boolean}`
- **Processing order (inside `LockService` script lock, 10 s):** check secret → dedupe check → `appendRow` → owner notification → auto-reply → write outcome columns → cache `submissionId`.
- **Errors:** `ok:false` with `code`. Anything other than `ok:true && stored:true` makes COMP-02 return `502`. COMP-02 uses a 10 s `AbortController` timeout.
- **Traces to:** FR-03, FR-05–FR-08, FR-15, NFR-06

#### API-03: Turnstile siteverify (third-party)
- **Type / operation:** `POST https://challenges.cloudflare.com/turnstile/v0/siteverify` (form-encoded `secret`, `response`, `remoteip`, `idempotency_key=submissionId`)
- **Caller → provider:** COMP-02 → Cloudflare
- **Auth:** `TURNSTILE_SECRET_KEY`
- **Response:** `{success, hostname, "error-codes": [...], challenge_ts, action}`. COMP-02 requires `success` and an allowed `hostname`.
- **Errors:** network error or non-200 → `503 VERIFY_UNAVAILABLE` (fail closed: nothing is stored or sent).
- **Traces to:** FR-04, AC-01.3

#### API-04: Owner notification and auto-reply emails (`MailApp.sendEmail`)
- **Owner notification:** `to: OWNER_EMAIL`, `replyTo: <visitor email>`, subject `New portfolio enquiry from <name>`, plain-text body with name, email, phone (if any), timestamp and full message (FR-07, AC-05.2).
- **Auto-reply:** `to: <visitor email>`, `name: AUTO_REPLY_SENDER_NAME` (e.g. "Kashaf Bagewadi"), `replyTo: OWNER_EMAIL`, subject `Thanks for getting in touch`. The plain-text body thanks the visitor by name, says "I'll get back to you within 2 business days", and includes a copy of their message truncated to 500 chars (FR-06; truncation per A-09 / Q-07) and the owner's email for follow-up. No HTML rendering of user input. The final wording is BRD Q-06.
- **Traces to:** FR-05, FR-06, FR-07, AC-02.1, AC-02.2, NFR-07

### 7.5 Key Flows

#### FLOW-01: Genuine visitor submits the form (US-02, US-03, US-04)
```mermaid
sequenceDiagram
    actor V as Visitor
    participant F as COMP-01 ContactForm
    participant T as Cloudflare Turnstile
    participant R as COMP-02 Route Handler
    participant G as COMP-04 Submission Relay
    participant S as COMP-05 Submissions Sheet
    V->>F: Fills name, email, message (+phone)
    T-->>F: Managed check passes silently, token
    V->>F: Clicks "Submit now"
    F->>F: COMP-03 validate, status=sending, button disabled
    F->>R: POST /api/contact (API-01)
    R->>R: Size check, COMP-03 validate, honeypot empty
    R->>T: siteverify (API-03)
    T-->>R: success=true
    R->>G: POST relay (API-02) with secret
    G->>G: Lock, secret ok, not duplicate
    G->>S: appendRow(Submission)
    G->>G: MailApp owner notification (API-04)
    G->>G: MailApp auto-reply to visitor (API-04)
    G->>S: write ownerNotification / autoReply
    G-->>R: ok, stored
    R-->>F: 200 {ok:true}
    F->>V: Success message (aria-live), form cleared
```
**Error paths:** relay fails or returns `stored:false` → `502` → COMP-01 shows an error and keeps the data. Email step fails after storing → still `200`, and the sheet shows `failed` (NFR-06). Network drop → COMP-01 `catch` → error state with mailto fallback (AC-04.2).

#### FLOW-02: Bot submission rejected (US-01)
```mermaid
sequenceDiagram
    actor B as Bot
    participant R as COMP-02 Route Handler
    participant T as Cloudflare Turnstile
    B->>R: POST /api/contact (honeypot filled)
    R-->>B: 200 {ok:true} (silent drop, nothing stored/sent)
    B->>R: POST /api/contact (no/invalid token)
    R->>T: siteverify
    T-->>R: success=false
    R-->>B: 403 BOT_CHECK_FAILED
    Note over R: COMP-04 never called, so no row, no owner email, no auto-reply (AC-01.1, AC-01.3, AC-02.3)
```

#### FLOW-03: Suspicious but genuine visitor (FR-02)
Turnstile managed mode shows an interactive checkbox inside the widget only when it can't pass the visitor silently. COMP-01 keeps the submit button enabled but, if no token is present yet at submit time, shows "Please complete the verification above" next to the widget instead of calling API-01.

### 7.6 UI Changes

All changes are in `app/components/Contact.jsx` (COMP-01). The existing `motion` entrance animations and Tailwind classes are kept.

- **Fields:** existing `name`, `email` and `message` gain `id`s, visually hidden `<label>`s (NFR-04; placeholders aren't labels), `aria-invalid` and `aria-describedby` pointing at a per-field error `<p>` (red text, `dark:` variant). The form uses `noValidate` so COMP-03 messages replace inconsistent native bubbles (FR-13).
- **Phone (FR-14, conditional on Q-06):** optional `type="tel"` input labelled "Phone (optional)", `autoComplete="tel"`. The grid becomes name/email on row 1 and phone on row 2.
- **Honeypot:** a `website` input in a wrapper styled `absolute -left-[9999px]`, with `aria-hidden`, `tabIndex={-1}` and `autoComplete="off"`.
- **Turnstile widget:** a container `<div>` above the submit button, rendered with `window.turnstile.render(el, {sitekey, theme: isDarkMode ? 'dark' : 'light', callback, 'expired-callback', 'error-callback'})`. `Contact` already receives `isDarkMode` from `app/page.js` but doesn't use it yet (NFR-09). The script loads through `next/script` with `lazyOnload` (NFR-08).
- **Submit button:** `disabled` and `aria-busy` while `sending`, label "Sending…" with reduced opacity and `cursor-not-allowed` (FR-12).
- **Status region:** replaces `<p>{result}</p>` with `<div role="status" aria-live="polite">` (AC-04.5). Success uses a green-tinted panel and error uses a red-tinted panel, both with light/dark variants built on the existing tokens (`dark:bg-darkHover/30`, etc.) (FR-10, FR-11, NFR-09). The error text includes a `mailto:` link to the owner as a fallback (AC-04.2).
- **Privacy note (NFR-05):** one line under the button: "Your details are used only to reply to your enquiry and are stored privately for up to 24 months." The wording depends on BRD Q-07 / Q-05.
- **States:** idle, invalid, sending, success and error, as described in §7.2. There is no empty or loading state beyond Turnstile's own widget spinner.

### 7.7 Integrations

| Service | Purpose | Interface | Auth | Limits / tier | Failure handling |
|---|---|---|---|---|---|
| Cloudflare Turnstile | Bot check (ADR-02) | Client widget + API-03 | Site key (public), secret key (server) | Free | Fail closed (503). Widget error → message asking to retry. |
| Google Apps Script | Relay, storage writes, email (ADR-01) | API-02 | Shared secret | Consumer: about 20k URL fetches a day, 6 min per execution, about 30 simultaneous executions | 502 to the client. Owner checks executions in the Apps Script dashboard. |
| Google Sheets | Store (ADR-03) | `SpreadsheetApp` | Owner's account | About 10M cells | Append failure → 502, no emails sent. |
| Gmail (`MailApp`) | Owner notification + auto-reply (ADR-04) | API-04 | Owner's account | About 100 recipients a day (consumer) | Recorded per row (`failed`). Visitor still sees success. |
| Vercel | Hosts site + COMP-02 | Route Handler | — | Hobby (free) | Function errors appear in Vercel logs. |
| Web3Forms | **Removed** from the form path (ADR-01) | — | — | — | The owner can delete the Web3Forms form or key after rollout. |

## 8. Cross-Cutting Concerns

- **Security (NFR-03):** no secrets in source. The Web3Forms `access_key` literal is removed. Server secrets (`TURNSTILE_SECRET_KEY`, `CONTACT_RELAY_URL`, `CONTACT_RELAY_SECRET`) are only read in COMP-02 through `process.env` and never prefixed `NEXT_PUBLIC_`. Only `NEXT_PUBLIC_TURNSTILE_SITE_KEY` is public by design. The relay secret and `OWNER_EMAIL` are Apps Script **Script Properties**, not literals in `Code.gs`. Inputs are validated server-side (COMP-03), size-limited, and written as plain text with formula-injection escaping. The relay URL never reaches the browser. Auto-reply abuse (BRD R-02) is reduced by sending only after verification, rate-limiting per recipient, and using fixed, plain-text content with a truncated message copy.
- **Performance (NFR-08):** the Turnstile script is loaded lazily and the widget renders only when the Contact section mounts. No new npm bundles. The submit round trip is about 1–3 s (siteverify plus the Apps Script cold start). The "Sending…" state covers it.
- **Reliability (NFR-06):** steps run in a fixed order (store first, then emails) under a script lock. Per-step outcomes are written to the row. Store failure is surfaced to the visitor (502, retry/mailto). Email failures appear in the sheet's `ownerNotification` and `autoReply` columns. Apps Script can email the owner a failure summary from its built-in failed-execution notifications (enable in triggers/settings). Retries reuse `submissionId`, so COMP-04 de-duplicates them.
- **Observability:** COMP-02 writes one structured `console.log` line per request: `{event:"contact_submit", outcome:"accepted|rejected:honeypot|rejected:turnstile|invalid|upstream_error", submissionId}`, with no PII. These logs feed Vercel's runtime logs (short retention on Hobby). Spam volume for OBJ-01 / AC-01.4 is measured from the Turnstile analytics dashboard (challenges issued and failed) plus junk rows the owner spots in the sheet. The pre-release baseline is still needed (BRD Q-01).
- **Accessibility (NFR-04):** labels, `aria-invalid` / `aria-describedby`, focus moves to the first invalid field, `role="status"` live region, button `aria-busy`, a keyboard-operable Turnstile widget (Cloudflare states WCAG 2.1 AA conformance), and colour plus text (not colour alone) for success and error.
- **Privacy and compliance (NFR-05):** privacy note on the form. Storage is limited to the owner's Google account and the Sheet is not shared. Retention is purged by COMP-06. No IP address or bot-check data is stored. Processors are Google, Cloudflare and Vercel. The privacy note names the purpose. Whether a fuller privacy policy is needed is BRD Q-07.

## 9. Deployment and Configuration

**Vercel environment variables** (Production + Preview; local dev in `.env.local`, already git-ignored):

| Name | Exposure | Purpose |
|---|---|---|
| `NEXT_PUBLIC_TURNSTILE_SITE_KEY` | Public | Widget rendering |
| `TURNSTILE_SECRET_KEY` | Server | API-03 |
| `CONTACT_RELAY_URL` | Server | Apps Script web app `/exec` URL (API-02) |
| `CONTACT_RELAY_SECRET` | Server | Shared secret for API-02 |
| `ALLOWED_HOSTNAMES` | Server | Comma-separated hostnames accepted from siteverify (production domain, `localhost`) |

**Apps Script Script Properties:** `CONTACT_RELAY_SECRET`, `OWNER_EMAIL`, `AUTO_REPLY_SENDER_NAME`, `RETENTION_MONTHS` (default 24).

**Local development:** use Cloudflare's published Turnstile test site and secret keys (always-pass and always-fail variants) and a separate test Sheet and Apps Script deployment.

**Rollout order**
1. Create the Turnstile widget (allowed domains: production domain + `localhost`).
2. Create the `Submissions` Sheet with its header row. Paste `integrations/apps-script/Code.gs` into its bound Apps Script. Set the Script Properties. Deploy as a web app (Execute as: Me, Anyone). Authorise the `MailApp` and `SpreadsheetApp` scopes. Add the monthly time-driven trigger for `purgeOldSubmissions` (if Q-05 is confirmed).
3. Set the Vercel env vars, then deploy a Preview and test FLOW-01 and FLOW-02 against it.
4. Merge to production. Send one real test submission and check the row, owner email and auto-reply.
5. After two weeks, compare spam against the baseline (AC-01.4). Then retire the Web3Forms key.

**Rollback:** redeploy the previous Vercel deployment (instant rollback). The old Web3Forms path is restored as long as its production key hasn't been revoked, so keep it until step 5. The Sheet and Apps Script can stay in place harmlessly.

## 10. Impact on Existing System

| File / Module | Change | Notes |
|---|---|---|
| `app/components/Contact.jsx` | Modified | Remove the Web3Forms call and `access_key`. Add status state machine, `try/catch` + timeout, field validation via COMP-03, labels and ARIA, honeypot, Turnstile widget (`next/script`), optional phone, styled live status region, privacy note. Start using the existing `isDarkMode` prop. |
| `app/api/contact/route.js` | New | COMP-02 |
| `app/lib/contact/validation.js` | New | COMP-03, shared by client and server |
| `integrations/apps-script/Code.gs` | New | COMP-04 + COMP-06 source (`doPost`, `purgeOldSubmissions`). Deployed by hand to Google. |
| `integrations/apps-script/README.md` | New | Short setup steps for the Sheet, Script Properties and deployment (§9) |
| `.env.local` (not committed) / Vercel project settings | New | Env vars in §9 |
| `package.json` | Unchanged | No new dependencies (Turnstile via script tag; Apps Script outside npm) |
| `assets/assets.js` | Unchanged | Status panels use text plus Tailwind only. No new icons. |
| `app/page.js`, other components | Unchanged | `Contact` already receives `isDarkMode` |

## 11. Traceability Matrix

| Requirement ID | Design elements | Notes |
|---|---|---|
| BR-01 | ADR-02, COMP-01, COMP-02, FLOW-02 | |
| BR-02 | ADR-04, COMP-04, API-04, FLOW-01 | |
| BR-03 | ADR-03, COMP-04, COMP-05, §7.1 | |
| BR-04 | COMP-01, §7.2, §7.6, API-01 errors | |
| BR-05 | ADR-01–ADR-04, §7.7 | All free tiers. Depends on BRD Q-04 (A-03) |
| BR-06 | COMP-01 phone field, §7.1 `phone` | Conditional on Q-06 |
| FR-01 | ADR-02, COMP-01 (widget + honeypot), COMP-02 (§7.3) | |
| FR-02 | ADR-02 (managed mode), FLOW-03 | |
| FR-03 | COMP-02 gate (§7.3), API-02 shared secret, FLOW-02 | |
| FR-04 | COMP-02, API-03 | |
| FR-05 | COMP-04, API-04 auto-reply, ADR-04 | |
| FR-06 | API-04 (sender name, reply-to, message copy) | Truncated copy: A-09 / Q-07 |
| FR-07 | COMP-04, API-04 owner notification | Replaces the Web3Forms email (ADR-01) |
| FR-08 | COMP-04, COMP-05, §7.1 | |
| FR-09 | COMP-05 (Sheets sort/filter/CSV export), ADR-03 | |
| FR-10 | COMP-01 success state (§7.2, §7.6) | |
| FR-11 | COMP-01 error state, API-01 error table | |
| FR-12 | COMP-01 disabled button, COMP-04 dedupe (§7.3) | |
| FR-13 | COMP-03, COMP-01 field errors | |
| FR-14 | COMP-01 phone input, COMP-03 phone rule, §7.1, API-04 | Conditional on Q-06 |
| FR-15 | COMP-03 + COMP-02 validation, COMP-04 ordering and re-check (§7.3) | |
| NFR-01 | ADR-01–ADR-04, §7.7 | |
| NFR-02 | ADR-02 managed mode | |
| NFR-03 | §8 Security, §9 env vars | Removes the hard-coded `access_key` |
| NFR-04 | §7.6, §8 Accessibility | |
| NFR-05 | Privacy note (§7.6), COMP-05 access, COMP-06 retention | Retention period: Q-05 |
| NFR-06 | API-02 processing order, outcome columns (§7.1), §8 Reliability | |
| NFR-07 | ADR-04 (Gmail-authenticated sender) | |
| NFR-08 | `next/script` `lazyOnload` (ADR-02, §7.6) | |
| NFR-09 | §7.6 (`isDarkMode`, `dark:` variants, theme tokens) | |
| US-01 / AC-01.1 | FLOW-02, §7.3 | |
| AC-01.2 | ADR-02, FLOW-01 | |
| AC-01.3 | API-03, §7.3 | |
| AC-01.4 | §8 Observability (Turnstile analytics + sheet review) | Target and baseline undefined: BRD Q-01 / Q-08 |
| US-02 / AC-02.1 | API-04 auto-reply, FLOW-01 | "Within a few minutes": MailApp sends synchronously |
| AC-02.2 | API-04 `replyTo: OWNER_EMAIL` | |
| AC-02.3 | §7.3, FLOW-02 | |
| US-03 / AC-03.1 | COMP-04 `appendRow`, §7.1 | |
| AC-03.2 | COMP-05 independent of inbox | |
| AC-03.3 | COMP-05 (Sheets filter/sort, File → Download CSV) | |
| US-04 / AC-04.1 | COMP-01 success state | |
| AC-04.2 | COMP-01 `catch` + timeout, mailto fallback | |
| AC-04.3 | COMP-01 disabled button, COMP-04 dedupe | |
| AC-04.4 | COMP-03, §7.6 field errors | |
| AC-04.5 | §7.6 `role="status"` live region | |
| US-05 / AC-05.1 | COMP-03 phone optional | Conditional on Q-06 |
| AC-05.2 | API-04 owner notification, §7.1 `phone` | Conditional on Q-06 |
| OBJ-01–OBJ-05 | Via BR-01–BR-05 above | OBJ-01 target open (BRD Q-01) |
| BRD D-01–D-05 | §7.7, §13 | D-01 Web3Forms retired (ADR-01) |
| BRD R-01–R-07 | ADR-01 (R-01), §7.3/§8 (R-02), ADR-02 (R-03), ADR-04 (R-04), §7.7 (R-05), §8 Privacy (R-06), §8 Observability (R-07) | |
| BRD Domain Model / TR- / RULE- | — | **Gap:** the BRD has none. `Submission` entity name assumed (A-02, Q-09) |

## 12. Risks and Technical Debt

| ID | Risk / debt | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | The Gmail `MailApp` daily quota (about 100 recipients) is exhausted, so auto-replies or notifications fail. | Low | Med | Spam is blocked before COMP-04. Outcome columns show failures. Revisit ADR-04 if volume grows. |
| R-02 | Apps Script code and config live outside the deploy pipeline and can drift from the repo copy. | Med | Low | Keep `Code.gs` in the repo with setup steps. Note the deployment version in the README. |
| R-03 | Apps Script web app behaviour (302 redirect, cold start of about 1–2 s, consumer limits) changes or is slow. | Low | Med | 10 s timeout, 502 with mailto fallback. Store-first ordering. |
| R-04 | Vercel Hobby is for non-commercial use. A freelance portfolio that solicits clients may be borderline. This applies to existing hosting, not just this change. | Low | Med | Owner to confirm (Q-10). Option 4 of ADR-01 needs no function. |
| R-05 | The auto-reply's copy of the message can be used by human spammers to deliver content to third parties. | Low | Med | Truncate to 500 chars as plain text, rate-limit per recipient (Q-07). |
| R-06 | Honeypot false positives from browser autofill silently drop a real enquiry (silent 200). | Low | High | `autoComplete="off"`, uncommon field name, off-screen. Owner can choose a visible error instead (Q-08). |
| R-07 | Debt: no test framework in the repo. COMP-03 and COMP-02 can't be unit-tested without adding one. | — | Low | Defer to Testing phase (04). COMP-03 is pure, which makes it easy to test. |

## 13. Dependencies

- **New services (all free):** Cloudflare Turnstile (free plan), Google Apps Script + Google Sheets + Gmail on the owner's consumer Google account, Vercel Hobby (already the presumed host).
- **New libraries:** none. Uses `next/script` and the platform `fetch`, `crypto.randomUUID` and `AbortController`.
- **Removed:** Web3Forms (BRD D-01) from the form path.
- **People:** Kashaf B. to create the accounts and keys, deploy the Apps Script, set env vars, and answer §15.

## 14. Assumptions

| ID | Assumption | Origin | Impact if wrong | Related question / ADR |
|---|---|---|---|---|
| A-01 | Designed against **draft BRD-PORT-27 v0.1** (no approvals). Its open questions are answered with the BRD's suggested defaults where they affect the design. | Unanswered question (non-interactive run) | Answers to BRD Q-02–Q-07 could change ADRs 01–04 | Q-01 |
| A-02 | The BRD's "submission" is the domain entity, named `Submission`. No other entities or lifecycles are intended. | Inferred (BRD has no Domain Model) | Renames in §7.1 and code | Q-09 |
| A-03 | A free Vercel serverless function is acceptable under "no paid backend" (BRD A-03 / Q-04 default). | Unanswered question | Switch to ADR-01 Option 4 (Apps Script only) | Q-01, ADR-01 |
| A-04 | An occasional interactive Turnstile check for suspicious traffic is acceptable (BRD Q-02 default). | Unanswered question | Would need invisible-only mode, with more spam getting through | Q-03, ADR-02 |
| A-05 | Google Sheets is acceptable as the store and Google as a processor (BRD Q-03 default). Web3Forms can be retired. | Unanswered question | Different store or a hybrid with Web3Forms | Q-01, Q-02, ADR-01, ADR-03 |
| A-06 | The owner has no custom email domain. Sending from the personal Gmail address is acceptable. | Inferred (only a Gmail address in `Footer.jsx`) | ADR-04 might change to Resend with a domain-authenticated sender | Q-04, ADR-04 |
| A-07 | Honeypot hits are silently dropped with a fake success. Turnstile failures get a visible error (BRD Q-09 default). | Inferred | UX of false positives | Q-08 |
| A-08 | If the row is stored but an email fails, the visitor is told it succeeded. The owner sees the failure in the sheet. | Inferred | Visitor might expect an auto-reply that never arrives | Q-08 |
| A-09 | The auto-reply includes the message copy truncated to 500 chars in plain text, and is limited to one per address per hour. | Inferred (FR-06 vs BRD R-02) | Abuse potential or a less helpful auto-reply | Q-07 |
| A-10 | Retention is 24 months, enforced by COMP-06 (BRD Q-07 default). | Unanswered question | Changes `RETENTION_MONTHS` or removes COMP-06 | Q-05 |
| A-11 | The phone field (FR-14) is included as an optional field (BRD Q-05 default "include"). | Unanswered question | Remove the phone input, rule and column | Q-06 |
| A-12 | Production is hosted on Vercel from this repo, and the Next.js server runtime (not static export) is used. | Codebase (`README.md`, empty `next.config.mjs`) | Route Handler location or host changes | Q-10 |

## 15. Open Questions

| ID | Question | Why it matters | Recommended answer | Assumption used meanwhile | Owner |
|---|---|---|---|---|---|
| Q-01 | Approve the architecture in ADR-01 (Vercel Route Handler + Apps Script + Sheet), and is a free Vercel function OK (BRD Q-04)? Should we proceed while BRD-PORT-27 is still a draft? | Shapes every component. | Yes to Option 2. Approve the BRD alongside this SDD. | A-01, A-03 | Kashaf B. |
| Q-02 | Is it OK to retire Web3Forms entirely (owner emails then come from MailApp)? | Removes a dependency and BRD Q-08. Changes the format of the owner email. | Yes, after a two-week overlap with the old key kept for rollback. | A-05 | Kashaf B. |
| Q-03 | Is Cloudflare Turnstile (managed mode, occasional checkbox) acceptable (BRD Q-02)? | Captcha choice and FR-02 behaviour. | Yes. | A-04 | Kashaf B. |
| Q-04 | Do you own a custom domain for email, and how many enquiries a day do you expect at peak? | Decides Gmail `MailApp` vs a domain-authenticated transactional service (ADR-04). | No domain needed, so Gmail is fine below about 50 a day. | A-06 | Kashaf B. |
| Q-05 | Retention period and privacy wording (BRD Q-07)? | Drives COMP-06 and the privacy note. | 24 months, one-line note as in §7.6. | A-10 | Kashaf B. |
| Q-06 | Include the optional phone field in PORT-27 or split it into a separate ticket (BRD Q-05)? | Scope of FR-14 / US-05. | Include (low effort, optional). | A-11 | Kashaf B. |
| Q-07 | Exact auto-reply wording, sender name, and whether to include the full message, a truncated copy or none (BRD Q-06 + abuse risk R-05)? | It's a public commitment, and a full copy can be used as a spam relay. | BRD's suggested wording, 500-char truncated copy, rate limit one per hour per address. | A-09 | Kashaf B. |
| Q-08 | For blocked or partial cases: silently drop honeypot hits (BRD Q-09), and show success when the row is stored but an email failed? | Visitor experience and false-positive visibility. | Yes to both. | A-07, A-08 | Kashaf B. |
| Q-09 | Confirm the entity name `Submission`, and add a Domain Model to the BRD in its next revision? | Naming consistency for Development and Testing. | `Submission`. | A-02 | BRD author |
| Q-10 | Confirm production hosting (Vercel Hobby, from this repo) and that Hobby terms are fine for your use. | The Route Handler needs a server runtime (R-04). | Vercel Hobby. | A-12 | Kashaf B. |
| Q-11 | What is the current weekly spam count and target (BRD Q-01)? | AC-01.4 can't be tested without it. Doesn't change the design. | Count for one week before release. Target ≥ 90% reduction. | — | Kashaf B. |

## 16. Glossary

| Term | Definition |
|---|---|
| Route Handler | Next.js App Router server endpoint (`app/**/route.js`) that runs as a serverless function on Vercel. |
| Turnstile (managed mode) | Cloudflare's free bot check. Usually invisible, it shows a checkbox only when a visitor looks suspicious. |
| siteverify | Turnstile's server-side token verification API. |
| Google Apps Script web app | A script deployed with a public `/exec` URL that runs `doPost(e)` as its owner. |
| `MailApp` / `SpreadsheetApp` / `CacheService` / `LockService` | Apps Script built-in services for sending mail, editing Sheets, short-lived key-value cache and mutual exclusion. |
| Script Properties | Apps Script's per-project key-value store for configuration and secrets. |
| Formula injection | A spreadsheet cell value starting with `=`, `+`, `-` or `@` that would be run as a formula. Prevented by prefixing `'`. |
