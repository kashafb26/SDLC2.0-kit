# Issue Templates

Every issue has the **common header** below, followed by the section for its type. Keep issues short: they say **what** and **why**. The **how** goes in the spec, written when the issue is picked up.

## Common header (all types)

```markdown
### <ID>: <outcome-focused title, in domain terms>
- **Type:** Story | FE | BE | DB | E2E | INFRA | SPIKE | Enabler · **Parent:** STORY-NN (tasks only)
- **Priority:** Must / Should / Could · **Wave:** W<n> · **Size:** ≤ ½ day (tasks) · **Status:** Ready / Blocked (Q-xx)
- **Traces to:** FR-xx, AC-xx.x, RULE-xx / TR-xx, COMP-xx, API-xx, FLOW-xx, WI-xx
- **Depends on:** <IDs> or none · **Blocks:** <IDs>
- **INVEST:** ✓ (or: exception and reason)

**Acceptance criteria** (2–4, each pass/fail)
- **AC-1** Given …, when …, then …
- **AC-2** Given …, when …, then …
```

## Story

```markdown
**User story:** As a <persona from the BRD>, I want <capability> so that <benefit>.
**Demonstrable outcome:** what can be shown to a stakeholder when it's done.
**Tasks:** TASK-NN.1 (DB), TASK-NN.2 (BE), TASK-NN.3 (FE), TASK-NN.4 (E2E)
```
The story's ACs reuse the BRD `AC-` IDs where possible.

## FE — Frontend

```markdown
**Screen / component:** <page/route, component (COMP-xx)>
**User-visible behaviour:** what the user sees and can do
**States to cover:** loading · empty · success · error · disabled (only those that apply)
**Accessibility:** labels, keyboard, focus, announcements (STD-A11Y-*)
**Responsive / theme:** breakpoints, dark mode (if relevant)
**Contract used:** API-xx (or a mock until the BE task is done)
```
Typical ACs: visible result, validation message, error state, accessibility behaviour.

## BE — Backend

```markdown
**Interface:** API-xx: <method/path or operation>, caller → provider
**Behaviour:** inputs → outputs, the business rules enforced (RULE-xx), state transitions (TR-xx)
**Errors:** each error case → status/code → effect
**Auth / security:** who may call it; validation (STD-SEC-*)
**Observability:** what is logged (no PII)
```
Typical ACs: success response, rule violation rejected, invalid input rejected, side effect recorded.

## DB — Database

```markdown
**Change:** new or changed entity/table/fields (names from the BRD Domain Model / SDD §7.1)
**Migration:** forward and rollback; data backfill if needed
**Constraints / indexes:** uniqueness, foreign keys, indexes that support the queries in API-xx
**Data safety:** existing data preserved; PII handling
```
Typical ACs: the migration applies and rolls back cleanly, a constraint rejects invalid data, existing rows are unaffected.

## E2E — Playwright

```markdown
**Scenarios:** one per story AC (cite AC IDs): happy path plus the key error path
**Preconditions / test data:** seeded data, accounts, mocks or third-party stubs
**Environments:** where it runs (local / CI / preview)
**Selectors policy:** role or label first; data-testid only as a fallback (STD-TST-*)
```
Typical ACs: scenario X passes in CI, the failure screenshot or trace is captured, the test is tagged with its story and AC IDs.

## INFRA — Infrastructure / DevOps

```markdown
**Resource / config:** environment, service, secret or variable (names only), pipeline step
**Environments affected:** dev / preview / staging / prod
**Rollback:** how to undo it
**Cost note:** INF-xx from the estimate, if any
```
Typical ACs: the resource exists in env X, the secret is readable by the app and not exposed to the client, the pipeline step passes.

## SPIKE — Time-boxed investigation

```markdown
**Question to answer:** the single question (links Q-xx / ADR-xx Proposed / WI-xx Low confidence)
**Time-box:** ≤ ½ day
**Output:** the decision and its evidence, recorded in <ADR-xx / spec / comment>; follow-up tasks created or updated
```
Typical ACs: the question is answered with evidence, the decision is recorded, affected tasks are re-sized or unblocked.

## Enabler

```markdown
**Why needed:** which stories it unblocks (STORY-xx), and what goes wrong without it
**Scope:** the minimum groundwork, and nothing speculative
```
