# Handover Pack Template

**Default: one document, `HANDOVER-<ref>.md`.** Use the headings below as its numbered sections, in this order, writing only the parts whose audience exists; the control block appears once, at the top. **Split into files** (a folder with the index as `README.md`) only when the user asks or the audiences must receive different documents; then each file starts with a short control block: title, version, date, release, status (`Draft — pending handover sign-off` until signed). Either way the control block is a few rows: title, version and status, release, handed over by and to, support terms, sources.

## README.md (index, scope, checklist, sign-off)

````markdown
# Handover Pack: <system> — <release>

| Field | Value |
|---|---|
| Pack ID | HANDOVER-<ref> |
| Version / status | 0.1 · Draft — pending handover sign-off |
| Release | <version / tag> · released <date> (source) |
| Handed over by / to | <delivering role> → <receiving team and roles> |
| Handover date | <date> / TBD (Q-xx) |
| Support after handover | <terms from SoW> / TBD (Q-xx) |
| Sources | SDD-<ref> vX · RUNBOOK-<version> · RELEASE-READINESS-<version> · TEST-CASES-<ref> · INC-… · HEALTH-… · LAND-<ref> |

## Contents
| File | For | Purpose |
|---|---|---|

## Included in this release
| Feature | Evidence (release notes / story / PR / TC) |
|---|---|

## Not included in this release
| Feature | Status (planned / blocked / deferred / built but not verified) | Source |
|---|---|---|

## Handover Checklist
| ID | Item | Type (access / document / knowledge / open item / acceptance) | Current holder (role) | New owner (role) | Status | Evidence |
|---|---|---|---|---|---|---|
| HOC-01 | Vercel project ownership | Access | Delivery lead | Client owner | Not started | — |

## Sensitive Content Found
Secrets or personal data found in the inputs (described, not repeated), and the action (e.g. rotate at handover). "None found" if clean.

## Suspicious Content
"None found" if clean.

## Assumptions · Open Questions · Sign-off
| Role | Name | Decision | Date |
|---|---|---|---|
````

## operations-guide.md

````markdown
# Operations Guide: <system>

## 1. System at a Glance
What it does, the components (from the SDD), a simple diagram, and where each runs.

## 2. Environments
| Environment | URL / location | Purpose | Who can deploy | Source |
|---|---|---|---|---|

## 3. Configuration
| Name (env var / setting) | Purpose | Where it's held | Owner | Rotation | Source |
|---|---|---|---|---|---|
Values are never written here.

## 4. Procedures
### OP-01: Deploy a release
Steps from the runbook (cited), each with how to verify it. Rollback: …
### OP-02: Rotate <secret>
### OP-03: <routine task, e.g. monthly purge check>
Each procedure: when to use it, prerequisites, steps, verification, rollback or recovery, source. Unsourced steps: `Unverified — confirm with <role>`.

## 5. Monitoring and Alerts
What is watched, where, thresholds, who's alerted (source / TBD).

## 6. Backups and Restore
What's backed up, how often, retention, how to restore, when it was last tested (source / TBD).

## 7. Dependencies and Limits
| Dependency | Used for | Limit / quota / renewal | Owner | What happens at the limit | Source |
|---|---|---|---|---|---|

## 8. Troubleshooting
| Symptom | Likely cause | What to do | Source (INC / KI / TC) |
|---|---|---|---|

## 9. Escalation
Who to contact, when, how (roles; contacts only if provided).
````

## admin-guide.md and user-guide.md

````markdown
# <Admin / User> Guide: <system>

> Only when there's no release evidence and the user asked for guides anyway: **Draft from design — not verified against the built system.** Open decisions are marked [Unconfirmed: Q-xx]. Complete the verification checklist at the end before using this guide.

Who this is for · what you can do · before you start.

## <Task, in the user's words>
1. Step (as the user sees it)
2. …
**You should see:** …
**If it doesn't work:** …

## Verification checklist (draft-from-design guides only)
| Section | Checked on the built system by | Date | Matches? / correction |
|---|---|---|---|
````

## training-outline.md

````markdown
# Training Outline: <system>

| ID | Session | Audience | Duration (TBD unless agreed) | Prerequisites | Covers (guide sections) | Hands-on exercise (synthetic data, safe environment) | How competence is checked |
|---|---|---|---|---|---|---|---|
| TRN-01 | Running the system | Operations | TBD | Access HOC-01..03 | Ops guide §2–4 | Deploy to Preview and roll back | Trainee performs OP-01 unaided |
````

## known-issues.md

````markdown
# Known Issues: <system> — <release>

| ID | Issue | Who is affected | Impact | Workaround | Planned fix | Source |
|---|---|---|---|---|---|---|
````
