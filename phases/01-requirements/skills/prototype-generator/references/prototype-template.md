# Prototype Document Template

One document per prototype. Follow the section order below. A section with nothing to record is **omitted** (the PoC plan in `clickable` mode) and the rest are numbered consecutively; end with one line, `Omitted (not applicable): <section names>`. Writing rules and detail levels are in `concise-writing.md`.

**IDs:** `SCR-01` screen, `EP-01` endpoint, `FAKE-01` mock or shortcut, `DEMO-01` demo step, `HYP-01` hypothesis, `SC-01` success criterion, `FIND-01` finding, `A-01` assumption, `Q-01` open question. Source IDs (`CAND-`, `US-`, `AC-`, `FR-`, `WF-`, `PAIN-`, `GOAL-`, `ADR-`) are cited, never renumbered.

````markdown
# Prototype: <name>

| Field | Value |
|---|---|
| Document ID / version | PROTO-<name> · 0.1 Draft |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Mode | clickable / poc |
| Question it answers | <one line> |
| Audience / session | <who sees it, when> |
| Inputs | DISC-<slug> / BRD-<ref> vX / SDD-<ref> vX |
| Stack | <project stack, or "default (no project stack)"> |
| Timebox | <e.g. 1 day> |
| Code | `prototypes/<name>/` · status: Written, not run / Running locally / Preview at <URL> |
| Detail level | brief / standard / full |

## 1. Brief
At most 5 lines: what the prototype shows, to whom, and what decision it informs.

### 1.1 Scope

| ID | Screen / endpoint | Shows | Traces | Notes |
|---|---|---|---|---|
| SCR-01 | Book an appointment | Pick clinic, service, slot; confirm | CAND-01, WF-02 | Slot rules `[I]` (Q-02) |

Out of scope: <IDs not built, and why (e.g. CAND-04 deferred, DEC-01)>.

### 1.2 What is faked

| ID | Mock or shortcut | Real version needs |
|---|---|---|
| FAKE-01 | No login; a role switcher picks Patient or Front desk | Authentication (BRD NFR-xx) |

### 1.3 How to run
Commands, the URL, and the environment variables (names only) for `poc`.

## 2. Demo Script

| Step | Do | Say (ties to) | Ask |
|---|---|---|---|
| DEMO-01 | Open the booking page as a patient | "Today this is a phone call…" (PAIN-01) | "Which services do patients ask for most?" |

Opening line, the order of steps, and the closing ask (what decision or feedback you want).

## 3. PoC Plan and Results (`poc` only)

**Hypothesis:** HYP-01 <statement> (tests ADR-0x).

| ID | Success criterion | Threshold | How measured | Result | Date / environment |
|---|---|---|---|---|---|
| SC-01 | End-to-end submit time | ≤ 3 s p95 over 20 runs (or TBD — Q-0x) | `scripts/measure.ts` | Not run | — |

Verdict: Confirmed / Not confirmed / Not run — and what it means for the ADR.

## 4. Findings

Before the session: the questions to resolve (cite `[I]` items and open questions). After: one row per finding.

| ID | Finding | Source (session, step) | Goes to | Status |
|---|---|---|---|---|
| FIND-01 | … | Session 2026-11-02, DEMO-03 | BRD (US-02 AC) / SDD (ADR-02) / CHG | Open |

## 5. Suspicious Content
Omit if none.

## 6. Assumptions

| ID | Assumption | Impact if wrong |
|---|---|---|

## 7. Open Questions

| ID | Question | Ask (role) | Affects |
|---|---|---|---|

Omitted (not applicable): <section names>
````
