# Document Control Block (cross-phase)

Use this at the top of every SDLC 2.0 document (BRD, HLD/LLD, ADR, test plan, release notes, RCA). Skills copy it into their own `references/` so each skill stays self-contained. When you change it here, update the copies too.

```markdown
## Document Control

| Field | Value |
|---|---|
| Document ID | <TYPE>-<ref> (e.g. BRD-42, HLD-42, TP-42) |
| Project | <project name> |
| Phase | <00 Discovery / 01 Requirements / 02 Design / 03 Development / 04 Testing / 05 Deployment / 06 Maintenance> |
| Version | 0.1 (Draft) |
| Status | Draft / In Review / Approved / Superseded |
| Date | <YYYY-MM-DD> |
| Prepared by | <author / "Generated with Claude, to be reviewed"> |
| Source | <issue URL / ticket key / file path / upstream document ID> |
| Traces to | <upstream document IDs, e.g. BRD-42 for a design doc> |

**Change log**

| Version | Date | Author | Change |
|---|---|---|---|
| 0.1 | <date> | <author> | Initial draft from <source> |
```

## ID prefixes in use across phases

| Prefix | Meaning | Defined in phase |
|---|---|---|
| SRC, GOAL, MET, PER, WF, PAIN, CON, CAND, DEC | Source, goal, success metric, persona, workflow, pain point, constraint, requirement candidate, decision | 00 Discovery |
| DLV, MS, CR, CHG | Deliverable, milestone, client responsibility, scope change (change request; approved changes are recorded in the SoW) | 00 Discovery |
| ASK | One ask within a change request (CHG-nn ASK-1) | 00 Discovery (change requests) |
| LAND- (doc), SYS, ACS, LIM | Landscape document, customer system, access item, confirmed environment limit or rule | 00 Discovery (environment intake) |
| BR, FR, NFR, US, AC | Business / functional / non-functional requirement, user story, acceptance criterion | 01 Requirements |
| TR, RULE | Lifecycle transition, business rule (from the BRD's Domain Model) | 01 Requirements |
| COMP, ADR, API, FLOW | Component, architecture decision, interface, key flow | 02 Design |
| REQ | Requirement extracted when no BRD exists (traceability fallback) | 02 Design |
| API- (doc), RL, EVT | API design document, rate-limit tier, published event | 02 Design (API design) |
| MAP- (doc), FM, DQ, REC | Data mapping document, field mapping, data-quality check, reconciliation check | 02 Design (data mapping) |
| WI, INF | Work item (story-point estimate), infrastructure cost item | 02 Design (estimation) |
| STD-<AREA> | Coding standard rule (e.g. STD-NAM-03) | 03 Development |
| STORY, TASK, ENB, W | User story, typed task (child of a story), enabler, delivery wave | 03 Development |
| SPEC-, REVIEW-, F | Spec for an issue, review report (per round), review finding | 03 Development |
| INT-, EP, WH, ERR, U | Integration contract, endpoint, webhook, error mapping, unknown | 03 Development (integrations) |
| SBX- (environment note) | Sandbox or local environment note | 03 Development (environments) |
| RA, ENV, TD, EC, XC, TC | Test risk area, environment, test data set, entry criterion, exit criterion, test case | 04 Testing |
| KI, CND, CHK, STEP, RB, SMK | Known issue, release condition, pre-deploy check, deployment step, rollback step, smoke check | 05 Deployment |
| HANDOVER- (pack), HOC, OP, TRN | Handover pack, handover checklist item, operations procedure, training session | 05 Deployment (handover) |
| T, CF, H, AI, HF, COST | Incident timeline entry, contributing factor, hypothesis, action item, health finding, cost finding | 06 Maintenance |
| STATUS- (doc), ISS, ACT, DN | Status report, current issue, action, decision needed | 06 Maintenance (status reports) |
| A, R, Q, D | Assumption, risk, open question, dependency | any |

Add new prefixes here when a phase introduces them, e.g. `ADR-` in Design and `TC-` in Testing.
