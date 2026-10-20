# Business Requirements Document: Contact Form Improvements (Spam Protection, Auto-Reply, Submission Storage, Feedback Messages)

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | BRD-PORT-27 |
| Project | my-portfolio (personal portfolio site, Next.js) |
| Version | 0.1 (Draft) |
| Status | Draft — pending stakeholder review |
| Date | 2026-10-19 |
| Prepared by | Generated with Claude, to be reviewed by Kashaf B. |
| Source | Jira PORT-27 (Story, Priority High, labels: contact, ux) — export file `inputs/PORT-27-contact-form.txt` |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | 2026-10-19 | Claude (draft) | Initial draft from Jira export PORT-27 |

## 2. Executive Summary

Since the portfolio went live, the contact form has been receiving a large volume of junk messages. PORT-27 asks for four improvements: spam protection that does not burden real visitors, an automatic "thank you" reply email that sets a 2-business-day response expectation, a permanent record of all submissions outside the owner's inbox, and clear success/error feedback on the form. The owner wants to achieve this at no cost and without running a paid backend. A recruiter has also asked for an optional phone number field, which is treated here as a candidate scope addition pending the owner's decision.

## 3. Background and Problem Statement

### 3.1 Current State

From the codebase (`sample-portfolio`):

- The site is a single-page Next.js 15 (App Router) / React 19 app styled with Tailwind 4 (`package.json`). There is no server-side API route, database or environment-variable configuration in the repo; `README.md` points at Vercel for deployment. *(Codebase)*
- The contact form lives in `app/components/Contact.jsx`. It has three required fields — `name` (text), `email` (type=email) and `message` (textarea) — and relies only on HTML `required` / `type=email` for validation. *(Codebase)*
- On submit, the browser POSTs the form directly to the third-party service **Web3Forms** (`https://api.web3forms.com/submit`) with an `access_key`. In the repository the key is the placeholder `"YOUR_ACCESS_KEY_HERE"`, so the production key is presumably injected or edited outside source control (see Q-08). *(Codebase)*
- Web3Forms forwards each submission to the owner's email (the footer shows `kashafbagewadi@gmail.com`, `app/components/Footer.jsx`). Submissions are therefore only kept in the inbox. *(Codebase + Source)*
- There is **no spam protection** (no captcha, honeypot, rate limiting or content filtering). *(Codebase)*
- Feedback is a single unstyled `<p>` showing "Sending....", then "Form Submitted Successfully", or the raw `data.message` from the API on failure. There is no `try/catch`, so a network error leaves the text stuck on "Sending....". The submit button is not disabled during submission, allowing double submits. *(Codebase)*
- No auto-reply is sent to the visitor. *(Codebase)*

### 3.2 Problem / Opportunity

- Junk submissions bury genuine enquiries (e.g. from recruiters and potential clients) and cost the owner time to triage.
- Visitors get no confirmation beyond a short on-page message, so they don't know whether, or when, they'll hear back — weakening the professional impression the portfolio is meant to create.
- Relying on the inbox alone as the record of enquiries risks losing them (deletion, filtering to spam) and makes it hard to review past contacts.

## 4. Business Objectives and Success Metrics

| ID | Objective | Success Metric / KPI | Target | Origin |
|---|---|---|---|---|
| OBJ-01 | Reduce junk messages reaching the owner | Spam submissions delivered to inbox per week (vs. pre-change baseline) | TBD — no baseline yet; proposed ≥ 90% reduction (see Q-01) | Source (AC "Spam reduced"); target Inferred |
| OBJ-02 | Avoid hurting genuine enquiries | Genuine visitors blocked or abandoning due to the challenge | Proposed: no known false positives; no visible puzzle for most visitors (see Q-02) | Source ("shouldn't annoy real people"); target Inferred |
| OBJ-03 | Set response expectations for every enquirer | % of valid submissions that trigger an auto-reply | 100% of non-spam submissions | Source (AC "Auto reply works") |
| OBJ-04 | Keep a durable record of enquiries | % of valid submissions retrievable outside the inbox | 100% | Source (description) |
| OBJ-05 | Keep running cost at zero | Monthly cost of contact-form tooling | £/$0 (free tiers only) | Source (comment by Kashaf B.) |

## 5. Scope

### 5.1 In Scope
- Spam protection on the existing contact form in `app/components/Contact.jsx`.
- Automatic acknowledgement email to the person who submitted the form.
- Persisting every valid submission to a store the owner can browse/search later.
- Clear, styled success and error states (including network failure and in-progress state).
- Optional phone number field — **conditional on owner approval** (see Q-05).

### 5.2 Out of Scope
- Building or paying for a custom backend, database server or paid SaaS plan (per owner's comment) — unless the owner revises the cost constraint.
- An admin UI inside the portfolio for viewing submissions (use the storage tool's own UI).
- CRM integration, lead scoring, or automated routing of enquiries.
- Changes to other page sections (Header, About, Services, Work, Footer).
- Multi-language support for the form or auto-reply.
- Fixing unrelated issues noticed during analysis (e.g. empty social links in `Footer.jsx`).

## 6. Stakeholders and Users

| Stakeholder / Persona | Role / Interest | Involvement |
|---|---|---|
| Kashaf B. (site owner, reporter) | Receives enquiries; wants less spam, a record of submissions, zero cost | Approver / Maintainer |
| Recruiters | Contact the owner about roles; requested optional phone field | User |
| Prospective clients / general visitors | Send questions or project enquiries | User |
| Web3Forms (or replacement form/email provider) | Third-party service that relays submissions | Informed (external dependency) |

## 7. Business Requirements

| ID | Business Requirement | Priority | Origin |
|---|---|---|---|
| BR-01 | The business needs junk/automated contact-form submissions to be stopped before they reach the owner, without deterring genuine visitors. | Must | Source (description bullet 1) |
| BR-02 | The business needs every genuine enquirer to receive an immediate acknowledgement that sets a response expectation of 2 business days. | Must | Source (description bullet 2) |
| BR-03 | The business needs a durable, reviewable record of all genuine submissions that does not depend on the email inbox. | Must | Source (description bullet 3) |
| BR-04 | The business needs visitors to clearly know whether their message was sent or what to do if it failed. | Must | Source (description bullet 4) |
| BR-05 | The business needs the solution to run at zero ongoing cost without operating a paid backend. | Must | Source (comment by Kashaf B.) |
| BR-06 | The business may need an optional way for enquirers (e.g. recruiters) to share a phone number. | Could | Source (comment by Recruiter-feedback) — pending owner decision |

## 8. Functional Requirements

| ID | Requirement | Priority | Traces to | Origin |
|---|---|---|---|---|
| FR-01 | The system shall verify each submission with a low-friction bot check (e.g. invisible/managed captcha such as Cloudflare Turnstile or hCaptcha, combined with a hidden honeypot field) before it is delivered, stored or acknowledged. | Must | BR-01 | Source ("captcha or similar"); mechanism Inferred |
| FR-02 | The system shall show an interactive challenge only when the bot check cannot pass the visitor silently. | Should | BR-01 | Inferred (from "shouldn't annoy real people") |
| FR-03 | The system shall reject submissions that fail the bot check without sending an email, storing the submission, or sending an auto-reply. | Must | BR-01, BR-02, BR-03 | Inferred |
| FR-04 | The system shall verify the bot-check token server-side (by the form provider or a serverless function), not only in the browser. | Must | BR-01 | Inferred |
| FR-05 | The system shall send an automatic reply email to the submitter's email address after a valid submission, thanking them and stating the owner will respond within 2 business days. | Must | BR-02 | Source (description bullet 2) |
| FR-06 | The auto-reply shall identify the sender as the portfolio owner, include a copy or summary of the submitted message, and provide a way to reply/contact the owner. | Should | BR-02 | Inferred |
| FR-07 | The system shall continue to notify the owner by email of each valid submission. | Must | BR-03 | Codebase (current Web3Forms behaviour) |
| FR-08 | The system shall save every valid submission (name, email, message, optional phone, timestamp) to a persistent store separate from the owner's inbox (e.g. Google Sheet, provider dashboard, or free-tier database). | Must | BR-03 | Source (description bullet 3); fields/timestamp Inferred |
| FR-09 | The owner shall be able to view, search/sort and export stored submissions. | Should | BR-03 | Inferred (from "look back at them") |
| FR-10 | The form shall display a visually distinct success message after a successful submission and clear the form. | Must | BR-04 | Source (description bullet 4); clear-form Codebase |
| FR-11 | The form shall display a visually distinct, human-readable error message when submission fails (validation, bot check, provider error or network error), keep the user's entered data, and suggest a fallback (retry or email the owner directly). | Must | BR-04 | Source (description bullet 4); details Inferred |
| FR-12 | The form shall show an in-progress state and disable the submit button while a submission is being sent, to prevent duplicate submissions. | Should | BR-04 | Inferred (gap found in `Contact.jsx`) |
| FR-13 | The form shall show field-level validation messages for missing name/message and invalid email before submission. | Should | BR-04 | Inferred |
| FR-14 | The form shall provide an optional phone number field that accepts common international formats and is included in the owner notification and stored record. | Could | BR-06 | Source (recruiter comment) — pending Q-05 |
| FR-15 | The auto-reply shall not be sent if the submitted email address is invalid or the submission failed. | Must | BR-02 | Inferred |

## 9. User Stories and Acceptance Criteria

### US-01: Block spam without annoying real visitors
As the site owner, I want automated junk submissions blocked so that only genuine enquiries reach me. *(Traces to FR-01–FR-04)*

- **AC-01.1** Given a submission from an automated client that fails the bot check (or fills the honeypot), when it is sent, then no owner email, stored record or auto-reply is produced.
- **AC-01.2** Given a genuine visitor on a normal browser, when they complete and submit the form, then the submission succeeds without them solving a visible puzzle in the typical case.
- **AC-01.3** Given a request posted directly to the submission endpoint without a valid bot-check token, when it is received, then it is rejected server-side.
- **AC-01.4** Given two weeks of operation after release, when spam received is compared with the pre-release baseline, then it has fallen by at least the agreed target (Q-01).

### US-02: Receive an acknowledgement
As a visitor who sent a message, I want an automatic confirmation email so that I know my message arrived and when to expect a reply. *(Traces to FR-05, FR-06, FR-15)*

- **AC-02.1** Given a valid submission with email `x@example.com`, when it is accepted, then an email is delivered to `x@example.com` within a few minutes thanking them and stating a response within 2 business days.
- **AC-02.2** Given the auto-reply, when the visitor replies to it, then the reply reaches the owner's address.
- **AC-02.3** Given a submission that is rejected (spam or error), when processing ends, then no auto-reply is sent.

### US-03: Keep a record of submissions
As the site owner, I want all genuine submissions saved outside my inbox so that I can look back at them later. *(Traces to FR-07–FR-09)*

- **AC-03.1** Given a valid submission, when it is accepted, then a record with name, email, message, phone (if given) and submission timestamp appears in the submission store.
- **AC-03.2** Given the owner deletes the notification email, when they open the submission store, then the submission is still present.
- **AC-03.3** Given multiple stored submissions, when the owner opens the store, then they can sort/filter by date and export them (e.g. CSV).

### US-04: Know whether my message was sent
As a visitor, I want clear success or error feedback so that I know whether to wait for a reply or try again. *(Traces to FR-10–FR-13)*

- **AC-04.1** Given a valid submission, when sending succeeds, then a styled success message is shown and the form is cleared.
- **AC-04.2** Given the network is unavailable, when the visitor submits, then a styled error message is shown (not stuck on "Sending…"), the entered data is kept, and the owner's email is offered as a fallback.
- **AC-04.3** Given a submission is in progress, when the visitor clicks submit again, then no duplicate submission is sent.
- **AC-04.4** Given an invalid email or empty required field, when the visitor submits, then a message identifies the field to fix.
- **AC-04.5** Given success/error messages, when read by a screen reader, then they are announced (e.g. via an `aria-live` region).

### US-05: Optionally share a phone number *(pending Q-05)*
As a recruiter, I want to optionally give my phone number so that the owner can call me if preferred. *(Traces to FR-14)*

- **AC-05.1** Given the phone field is left blank, when the form is submitted, then submission succeeds.
- **AC-05.2** Given a phone number is entered, when the submission is accepted, then the number appears in the owner notification and the stored record.

## 10. Non-Functional Requirements

| ID | Category | Requirement | Priority | Origin |
|---|---|---|---|---|
| NFR-01 | Cost | The solution shall use only free tiers / free services with no paid backend. | Must | Source (comment by Kashaf B.) |
| NFR-02 | Usability | The bot check shall add no mandatory visible interaction for the majority of genuine visitors. | Must | Source ("shouldn't annoy real people") |
| NFR-03 | Security | Secrets (captcha secret keys, storage/API credentials) shall not be committed to the repo or exposed in client code beyond keys designed to be public. | Must | Inferred (repo currently has a hard-coded `access_key` placeholder in `Contact.jsx`) |
| NFR-04 | Accessibility | The form, captcha widget and status messages shall meet WCAG 2.1 AA (labels, keyboard operability, announced status). | Should | Inferred |
| NFR-05 | Privacy / Compliance | The form shall state how submitted personal data is used and stored (short privacy notice), and stored data shall be accessible only to the owner. | Should | Inferred (PII now stored outside inbox) |
| NFR-06 | Reliability | Owner notification, storage and auto-reply shall succeed for every valid submission; failure of one shall be detectable by the owner. | Should | Inferred |
| NFR-07 | Deliverability | Auto-reply emails should not be flagged as spam by major providers (sent from a properly authenticated sender). | Should | Inferred |
| NFR-08 | Performance | Adding the bot check shall not noticeably slow page load (script loaded lazily/asynchronously). | Could | Inferred |
| NFR-09 | Consistency | New UI states shall match the existing light/dark theme and Tailwind styling. | Should | Codebase (`app/page.js` dark mode, `Contact.jsx` styles) |

## 11. Data Requirements

- **Captured:** name, email, message (existing); phone (optional, if approved); submission timestamp; bot-check result (not stored long term).
- **Stored (new):** each valid submission in a persistent store chosen per Q-03. This is personal data (PII) of visitors.
- **Transmitted:** to the form provider (currently Web3Forms), the captcha provider, the storage target, and back to the visitor in the auto-reply.
- **Ownership & access:** owned by Kashaf B.; access restricted to the owner's account(s).
- **Retention:** not specified — proposed default 24 months, then delete (see Q-07).
- **Privacy:** visitors should be told their data is used only to respond to their enquiry; if the store is a third party (e.g. Google Sheets, provider dashboard), that processor should be acceptable under applicable data-protection rules (e.g. UK/EU GDPR if relevant visitors are covered).

## 12. Impact on Existing System

| Area / Component | Impact | Notes |
|---|---|---|
| `app/components/Contact.jsx` | Modified | Add bot-check widget/honeypot, optional phone field, status/error handling with `try/catch`, disabled-while-sending button, styled messages, field validation. |
| `assets/assets.js` | Possibly modified | Only if new icons for success/error states are added. |
| Environment configuration (Vercel / `.env.local`) | New | Captcha site/secret keys, form-provider access key, storage credentials; `.env*` already git-ignored (`.gitignore`). |
| Serverless function (e.g. `app/api/contact/route.js`) | New (option-dependent) | Only if the chosen approach needs server-side token verification, storage writes or auto-reply sending that the provider cannot do on a free plan. Runs on Vercel's free tier, not a paid backend. |
| Web3Forms configuration | Modified / possibly replaced | Enable spam features and autoresponder if available on the free plan; otherwise switch provider (see D-01, R-01). |
| `package.json` | Possibly modified | Captcha React wrapper or email/storage SDK, depending on option chosen. |
| Other components (`Header`, `About`, `Services`, `Work`, `Footer`, `Navbar`) | Unaffected | — |

## 13. Dependencies and Constraints

### 13.1 Dependencies
| ID | Dependency | Type | Notes |
|---|---|---|---|
| D-01 | Form-relay provider (currently Web3Forms) | Third-party | Must support (or be replaced by one that supports) captcha verification, autoresponder and submission storage on a free plan. Plan features must be verified. |
| D-02 | Captcha / bot-check provider (e.g. Cloudflare Turnstile, hCaptcha) | Third-party | Free tier; requires site key and secret key. |
| D-03 | Submission store (e.g. provider dashboard, Google Sheets, Supabase/Firebase free tier) | Third-party | Choice per Q-03. |
| D-04 | Email sending for auto-reply (provider autoresponder or free transactional email service) | Third-party | Sender domain authentication may be needed for deliverability (NFR-07). |
| D-05 | Hosting (Vercel per README) | External | Needed only if a serverless function is introduced. |

### 13.2 Constraints
- **Zero cost, no paid backend** (owner comment). Free-tier limits (monthly submissions, emails) apply.
- **Static/client-side form today:** there is no existing server code; any server-side verification must be via the provider or a free serverless function.
- **Stack:** Next.js 15 App Router, React 19, Tailwind 4, `motion` animations (`package.json`).

## 14. Assumptions

| ID | Assumption | Origin | Impact if wrong |
|---|---|---|---|
| A-01 | The production site uses a real Web3Forms access key configured outside the repo, and submissions currently reach the owner's inbox. | Codebase (placeholder key in `Contact.jsx`) + Source ("getting a lot of junk messages") | Current-state analysis and provider choice may change. |
| A-02 | "Spam" means automated/bot submissions; manual human spam is a secondary concern. | Inferred | Captcha alone won't help; content filtering would be needed. |
| A-03 | Hosting on Vercel free tier with a serverless function counts as "not paying for a backend". | Inferred | If not acceptable, solution must rely solely on third-party form/email services. |
| A-04 | "2 business days" refers to Mon–Fri in the owner's local time zone and is a fixed message, not a tracked SLA. | Inferred | Wording of auto-reply / need for tracking. |
| A-05 | The phone field request from "Recruiter-feedback" is a suggestion, not an approved requirement. | Inferred | Scope of US-05. |
| A-06 | Site is aimed at an international audience (recruiters/clients), so phone validation should be lenient. | Inferred | Phone validation rules. |

## 15. Risks

| ID | Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|---|
| R-01 | Autoresponder and/or submission storage may be paid-only features of Web3Forms (or similar providers), conflicting with the zero-cost constraint. | Med | High | Verify provider plan features early; fallback: free serverless function + free email service + Google Sheet / free-tier DB. |
| R-02 | Auto-reply can be abused to send emails to arbitrary addresses ("email bombing" via the form) if bots bypass protection. | Med | Med | Send auto-reply only after server-side bot verification (FR-03/FR-04); rate-limit; keep auto-reply content generic. |
| R-03 | Captcha causes friction or accessibility issues, deterring genuine enquiries. | Low | High | Use invisible/managed mode (NFR-02), test with keyboard/screen reader (NFR-04). |
| R-04 | Auto-reply emails land in recipients' spam folders. | Med | Med | Authenticated sender (SPF/DKIM) or reputable provider (NFR-07). |
| R-05 | Free-tier quotas exceeded during a spam wave or traffic spike. | Low | Med | Block spam before it counts against email/storage quotas; monitor usage. |
| R-06 | Storing visitor PII in a third-party store without notice creates privacy/compliance exposure. | Low | Med | Privacy notice + restricted access + retention policy (NFR-05, Q-07). |
| R-07 | "Spam reduced" can't be measured because there's no baseline. | High | Low | Count spam for a week before release, or estimate from inbox (Q-01). |

## 16. Open Questions

| ID | Question | Why it matters | Suggested default | Owner |
|---|---|---|---|---|
| Q-01 | What does "spam reduced" mean in numbers, and what is today's spam volume? | Reporter's acceptance criterion is not testable as written. | Measure current weekly spam; target ≥ 90% reduction with zero known blocked genuine messages. | Kashaf B. |
| Q-02 | Is an occasional visible challenge acceptable, or must protection be fully invisible? | Determines captcha choice and mode. | Invisible/managed captcha + honeypot; visible challenge only for suspicious traffic. | Kashaf B. |
| Q-03 | Where should submissions be stored (provider dashboard, Google Sheet, Supabase/Firebase free tier, other)? | Drives design, privacy and ability to search/export. | Google Sheet (free, familiar, exportable) or provider dashboard if free. | Kashaf B. |
| Q-04 | Is a free serverless function on Vercel acceptable under "I don't want to pay for a backend"? | Several free solutions need a small server-side function for verification/auto-reply. | Yes — free tier only. | Kashaf B. |
| Q-05 | Should the optional phone field (recruiter suggestion) be included in this story or split into a separate ticket? | Scope control; comment came from a non-owner. | Include as optional field (low effort), or split if the owner prefers to keep PORT-27 focused. | Kashaf B. |
| Q-06 | What exact wording, sender name and reply-to address should the auto-reply use? Is the "within 2 business days" promise firm? | Public commitment on the owner's behalf; affects trust. | "Thanks for getting in touch, [name] — I'll get back to you within 2 business days. — Kashaf", reply-to owner's address. | Kashaf B. |
| Q-07 | How long should stored submissions be kept, and is a privacy notice needed on the form? | PII handling and compliance. | Keep 24 months; add a one-line privacy note under the form. | Kashaf B. |
| Q-08 | How is the Web3Forms access key provided in production, given the repo holds a placeholder? | Confirms current behaviour and where new secrets should live. | Move all keys to Vercel environment variables. | Kashaf B. |
| Q-09 | Should the owner be notified when spam is blocked, or should it be silently dropped? | Owner may want to audit false positives. | Silently drop; optionally log a count. | Kashaf B. |

## 17. Glossary
| Term | Definition |
|---|---|
| Web3Forms | Third-party form-to-email service currently used by the contact form. |
| Captcha / bot check | Mechanism to distinguish humans from automated clients (e.g. Cloudflare Turnstile, hCaptcha, reCAPTCHA). |
| Honeypot | Hidden form field that humans don't fill in but bots often do; submissions with it filled are rejected. |
| Auto-reply / autoresponder | Automatic acknowledgement email sent to the person who submitted the form. |
| Business days | Working days, assumed Monday–Friday excluding public holidays (A-04). |
| PII | Personally identifiable information (name, email, phone, message content). |

## Appendix A: Source Requirement

Verbatim from Jira export `PORT-27-contact-form.txt`:

```
Key: PORT-27
Type: Story
Summary: Improve contact form - stop spam, auto reply, keep submissions
Reporter: Kashaf B.
Priority: High
Labels: contact, ux

Description:
Since the portfolio went live I'm getting a lot of junk messages through the contact form. I need:
- Spam protection on the contact form (captcha or similar, but it shouldn't annoy real people)
- When someone sends a message they should get an automatic reply email saying thanks and that I'll respond within 2 business days
- All submissions should be saved somewhere so I can look back at them, not just in my inbox
- Show a proper success / error message to the user

Acceptance Criteria (from reporter):
- Spam reduced
- Auto reply works

Comments:
[Kashaf B., 3 days ago] Would be nice to keep it free - I don't want to pay for a backend.
[Recruiter-feedback, 2 days ago] Can you also add a phone number field? Optional.
```
