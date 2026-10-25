# Estimate Template and Conventions

Follow this structure and order. A section that doesn't apply is **omitted** and the rest are numbered consecutively, with no gaps; end the document with one line, `Omitted (not applicable): <section names>`. The detail levels and writing rules are in `concise-writing.md`; read it before writing.

## Conventions

**IDs** — stable and sequential within the document:
- `WI-01` Work item (story, task or spike to be estimated)
- `INF-01` Infrastructure cost item
- `R-01` Delivery risk, `A-01` Assumption, `Q-01` Open question

Design IDs (`COMP-`, `API-`, `FLOW-`, `ADR-`) and BRD IDs (`FR-`, `NFR-`, `RULE-`, `TR-`) are referenced as-is.

**Story points** — Fibonacci `1, 2, 3, 5, 8, 13`, relative to the reference stories in §3. Nothing above 13: split it, or add a spike. Never convert an item's points to hours.

**Confidence** — `High` (clear design, known technology), `Medium` (some unknowns), `Low` (depends on a proposed ADR or open question, new technology, or an unclear integration). Low-confidence items also give a points range.

**Sources** — every velocity, price and unit cost cites `User (date)`, a document (path/§), or a pricing page (URL, retrieved date). Otherwise it is `TBD (Q-xx)`.

**Money** — state the currency and whether prices include tax. Show monthly and annual figures, and keep one-off costs separate.

---

## Template

````markdown
# Estimate: <Feature / Change Title>

## 1. Document Control

| Field | Value |
|---|---|
| Document ID | EST-<ref> |
| Version / status | 0.1 · Draft — for team refinement |
| Date / prepared by | <YYYY-MM-DD> · <author / "Generated with Claude, to be reviewed"> |
| Detail level | brief / standard / full |
| Traces to | SDD-<ref> vX (status), BRD-<ref> vX (status) |

Change log — add from the second version, with the reason for any re-estimate: `| Version | Date | Change |`.

Approvals — one row per approver (e.g. Delivery lead / Product owner; once approved, IDs are permanent): `| Name / role | Decision | Date |`, `Pending` until decided.

## 2. Summary

| Measure | Estimate | Confidence | Basis |
|---|---|---|---|
| Size | <N> points (range <low>–<high>) | Medium | §5 |
| Forecast | <x>–<y> sprints (<weeks>) incl. contingency / TBD (Q-xx) | ... | §6 |
| Deadline fit | Fits / At risk / Doesn't fit / Unknown | ... | §6 |
| Infrastructure cost | <cur> <m>/month, <cur> <a>/year (+ <cur> <o> one-off) / partly TBD | ... | §7 |
| Delivery risk | Low / Medium / High | ... | §8 |

Top drivers of uncertainty: 1) … 2) … 3) …

## 3. Estimation Basis

| Input | Value | Source |
|---|---|---|
| Story-point reference stories | 1 = …, 3 = …, 8 = … | Team / Proposed anchors (A-01) |
| Velocity | <low>–<high> points per sprint / TBD | User (date) / TBD (Q-01) |
| Sprint length, team | 2 weeks, <n> developers, availability … | ... |
| Deadline | <date> | BRD §x / Discovery CON-xx / User |
| Environments | dev, staging, prod | SDD §9 / User |
| Load assumptions | users, requests, data volume | BRD NFR-xx / A-0x |
| Pricing basis | Cloud list prices (region) / Internal unit costs | Source + date |

## 4. Scope of the Estimate
- **Included:** the SDD version and sections estimated.
- **Excluded:** only what the SDD, BRD or user excluded (cite), plus labour cost (not in scope for this skill). Undecided items go in §11.
- **Design gaps found:** possible missing work, raised as questions (Q-xx), not estimated.

## 5. Work Breakdown and Story Points

Grouped by component or epic.

### <Epic / COMP-01 name>

| ID | Work item | Type (Feature / Data / Integration / Infra / Test / Release / Spike) | Delivers (COMP / API / FR / RULE) | Points | Range (if Low) | Confidence | Depends on | Notes |
|---|---|---|---|---|---|---|---|---|
| WI-01 | ... | Feature | COMP-01, API-01, FR-02 | 5 | — | High | — | |
| WI-02 | Spike: evaluate ... | Spike | ADR-03 (Proposed) | 2 (time-boxed) | — | — | — | Resolves Q-02 |

### Totals

| Priority | Points (most likely) | Range |
|---|---|---|
| Must | ... | ... |
| Should | ... | ... |
| Could | ... | ... |
| **Total** | ... | ... |

## 6. Delivery Forecast
Show the arithmetic:
- Best case: <low points> ÷ <high velocity> = <x> sprints
- Likely: <points> ÷ <mid velocity> = <y> sprints
- Worst case: <high points> ÷ <low velocity> = <z> sprints
- Contingency: <n>% / <n> sprint(s), because <reason>
- **Forecast:** <x>–<z> sprints (+ contingency) = <weeks>. Deadline <date>: **Fits / At risk / Doesn't fit** (gap: …)

If velocity is unknown: "Forecast TBD — needs velocity (Q-01)". Totals in points still stand.

Optional: sequencing or critical path (which items block others), as a list or a Mermaid gantt chart.

## 7. Infrastructure Cost

Deployment model: Cloud (<provider>, <region>) / On-prem / Hybrid.

| ID | Resource | Purpose (COMP) | Env | Sizing / quantity | Unit price (source, date) | Monthly | One-off | Notes |
|---|---|---|---|---|---|---|---|---|
| INF-01 | ... | COMP-03 | prod | ... | ... | ... | — | Free tier limit … |

| Environment | Monthly | Annual | One-off |
|---|---|---|---|
| prod | ... | ... | ... |
| non-prod | ... | ... | ... |
| **Total** | ... | ... | ... |

**Cost drivers and sensitivity:** what moves the cost (e.g. "each extra 10k bookings/month adds ~…") and where free tiers end.
**TBD items:** which costs are unknown and what's needed (Q-xx).

## 8. Delivery Risk Assessment

**Overall rating:** Low / Medium / High, because …

| ID | Risk | Source (ADR / Q / dependency) | Likelihood | Impact | Effect on estimate (points / sprints / cost) | Mitigation |
|---|---|---|---|---|---|---|
| R-01 | ... | ADR-02 Proposed | Med | High | +8 pts / +1 sprint | Spike WI-02 |

## 9. Coverage Matrix
Every SDD element in scope, with no omissions.

| Design element | Work items | Notes |
|---|---|---|
| COMP-01 | WI-01, WI-03 | |
| API-02 | — | **Gap**: see Q-04 |

## 10. Assumptions

| ID | Assumption | Effect if wrong | Related question |
|---|---|---|---|

## 11. Open Questions

| ID | Question | Ask (role) | Affects (WI / INF / forecast) | Suggested answer |
|---|---|---|---|---|
````
