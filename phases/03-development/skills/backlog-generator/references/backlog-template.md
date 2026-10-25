# Backlog Template

````markdown
# Backlog: <Feature / Release Title>

## 1. Document Control
| Field | Value |
|---|---|
| Document ID | BACKLOG-<ref> |
| Version / status | 0.1 · Draft — for team refinement |
| Date | <YYYY-MM-DD> |
| Detail level | brief / standard / full |
| Traces to | BRD-<ref> vX · SDD-<ref> vX · EST-<ref> vX · STD-<project> vX (status of each) |
| GitHub | Not created / <repo>, milestones W1…Wn |

Change log — add from the second version: `| Version | Date | Change |`.
Approvals — one row per approver (once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Summary
- Stories: <n> · Tasks: <n> (FE <n>, BE <n>, DB <n>, E2E <n>, INFRA <n>, SPIKE <n>) · Enablers: <n>
- Waves: <n> · Critical path: <ID → ID → …> (<n> tasks)
- Estimate cross-check: <n> half-day tasks against <n> points in EST-<ref>. Note any notable differences per WI.
- Blocked: <IDs> (Q-xx)

## 3. Definition of Ready and Definition of Done
Cite `CODING-STANDARDS.md` §14 if it exists. Otherwise list the defaults, marked as assumptions:
- **Ready:** 2–4 testable ACs; dependencies done or mocked; trace IDs present; spec approved before coding; ≤ ½ day.
- **Done:** ACs pass with automated tests (E2E for story ACs); standards met; code review approved; CI green; merged; docs updated.

## 4. Wave Plan

```mermaid
flowchart LR
  subgraph W1[W1: <goal>]
    T0101[TASK-01.1 DB]
    E01[ENB-01]
  end
  subgraph W2[W2: <goal>]
    T0102[TASK-01.2 BE]
    T0103[TASK-01.3 FE]
  end
  T0101 --> T0102
  E01 --> T0103
```

### W1: <goal: what is demonstrable at the end>
| Lane | Issues (parallel) |
|---|---|
| BE | TASK-01.1, … |
| FE | ENB-01, … |

**Exit criteria:**
- [ ] …
- [ ] …

### W2: …

### Critical Path
<ID → ID → …>, and what would shorten it (e.g. contract-first mocks, an earlier spike).

### Capacity
Team assumptions (roles and count), parallel lanes per wave, and the bottleneck role. "Unknown, see Q-xx" if not given.

## 5. Stories and Tasks

Ordered by wave, then story. Each issue uses the templates in issue-templates.md.

### STORY-01: …
…
#### TASK-01.1: … (DB)
…

## 6. Enablers and Spikes
ENB-xx and standalone SPIKE items not under a story.

## 7. Coverage Matrix
| Source ID | Issues | Notes |
|---|---|---|
| FR-01 | STORY-01, TASK-01.2 | |
| AC-03.1 | STORY-03 (AC-1), TASK-03.4 | |
| COMP-02 | TASK-01.2, TASK-02.2 | |
| WI-05 (5 pts) | TASK-02.1, TASK-02.2 (2 × ½ day) | |
| FR-14 | — | **Gap** / Won't (BRD §5.2) |

## 8. Assumptions
| ID | Assumption | Impact if wrong | Related question |
|---|---|---|---|

## 9. Open Questions
| ID | Question | Ask (role) | Blocks |
|---|---|---|---|
````
