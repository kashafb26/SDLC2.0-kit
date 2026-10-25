# SDLC2.0-kit
Common Skills and Agents to build AI applications following SDLC 2.0

**In the kit:** 24 skills and 15 agents across 7 lifecycle phases (00 Discovery → 06 Maintenance). Skills are slash commands you type; agents are specialists you ask for by name. Jump to [Installing and using the kit](#installing-and-using-the-kit) to set it up in a project, or to the [Index](#index) for the full list.

> [!IMPORTANT]
> **Core rule for every skill and agent: don't assume anything; ask for clarification.**
> - When something is unclear, the skill or agent **asks you a clarifying question** instead of guessing.
> - If it has to make an assumption (you asked it to proceed, a question went unanswered, or it couldn't ask), the assumption is **recorded in the document's Assumptions section**.
> - Any detail that still needs input is **recorded in the Open Questions section**.
>
> Nothing is assumed silently. See [CONTRIBUTING.md](CONTRIBUTING.md#core-rule-dont-assume-ask) for how skills and agents must implement this.

## SDLC 2.0 overview

Skills and agents are grouped by the lifecycle phase they serve. Each phase consumes the previous phase's artifacts and produces the inputs for the next, and stable IDs carry traceability across phases:

```
00 Discovery ──DISC (GOAL/PER/WF/CAND)──▶ 01 Requirements ──BRD (BR/FR/NFR/AC/RULE/TR)──▶ 02 Design ──SDD (COMP/API/ADR)──┐
                                                                                                │                         │
                                                                                      EST (WI/INF, risk)◀─────────────────┘
                                                                                                │
         STD (coding standards) ──▶ 03 Development: BACKLOG (STORY/TASK/W) ──▶ SPEC ──▶ code ──▶ REVIEW ──▶ merge
                                                                                                │
06 Maintenance ◀── release notes, runbooks ── 05 Deployment ◀── test results ── 04 Testing ◀────┘
```

| Phase | Purpose | Artifacts | Status |
|---|---|---|---|
| 00 Discovery | Understand the problem, users and goals before defining requirements | Discovery brief, interview guide, assumptions log, environment landscape and questionnaire, codebase map (existing systems), scoping / SoW, change requests | Available |
| 01 Requirements | Understand and agree what to build | BRD, user stories, acceptance criteria, prototypes (clickable or PoC) with demo script | Available |
| 02 Design | Decide how to build it, and estimate it | SDD (HLD/LLD, ADRs, interfaces), threat model, API design (OpenAPI), data mapping, estimate (story points, infra cost, delivery risk) | Available |
| 03 Development | Plan and build it to standard | Coding standards, backlog and wave plan, specs, sandbox and local environments as code, code, code reviews | Available |
| 04 Testing | Prove it meets the requirements | Test plan, test cases (+ CSV for test management tools), security review with sign-off | Available |
| 05 Deployment | Ship it safely and hand it over | Readiness (go/no-go) report with release notes, deployment runbook, handover pack | Available |
| 06 Maintenance | Keep it healthy and affordable; report status | Incident RCA (post-mortem), health review (documentation drift, dependency/security), cost review (AWS/Azure/GCP), status reports | Available |

## End-to-end workflow

Run the commands in the target project, in this order. Each step reads the previous step's document, so the IDs stay traceable from a discovery goal down to a reviewed line of code. Steps are optional where noted. Each skill says when its input is missing and asks before continuing.

| # | Step | Command | Writes (in the target project) |
|---|---|---|---|
| 1 | Discovery *(optional, for new initiatives)* | `/discovery-brief-generator <notes/emails/tickets>` | `docs/discovery/DISC-<slug>.md` |
| 1a | Environment intake *(customer engagements; early, alongside discovery)* | `/environment-intake-generator <ref> [inputs]` | `docs/discovery/LAND-<ref>-<slug>.md` (+ questionnaire) |
| 1b | Scoping / SoW *(agency engagements; revise after step 4)* | `/sow-generator <ref> [scoping\|sow]` | `docs/scoping/SOW-<ref>-<slug>.md` (+ `.docx`) |
| 1c | Codebase map *(existing systems; first days on a repo)* | `/codebase-map-generator [repo] [deep: <paths>]` | `docs/discovery/CODEMAP-<repo>.md` (as-is architecture, onboarding guide, hotspots, glossary) → baseline for steps 3, 3d and 4 |
| 2 | Requirements | `/brd-generator <issue \| DISC path \| file>` | `docs/requirements/brd/BRD-<ref>-<slug>.md` (one BRD per initiative, however many candidates) |
| 2b | Prototype *(to validate flows with users, or prove feasibility; works from the DISC too)* | `/prototype-generator <DISC \| BRD \| SDD> [clickable \| poc] [scope]` | `prototypes/<name>/` + `docs/prototypes/PROTO-<name>.md` (brief, demo script, PoC results, findings) → findings back into steps 2–3 |
| 3 | Design | `/design-doc-generator BRD-<ref>` | `docs/design/SDD-<ref>-<slug>.md` |
| 3b | API design *(when the project exposes an API)* | `/api-design-generator SDD-<ref>` | `docs/api/API-<ref>-<slug>.md` + `docs/api/openapi/<name>.yaml` |
| 3c | Data mapping *(when data is migrated or synced from another system)* | `/data-mapping-generator <source> SDD-<ref> [csv]` | `docs/data/MAP-<ref>-<slug>.md` (+ `.csv`) |
| 3d | Threat model *(designs with personal data, payments or internet exposure)* | `/threat-model-generator SDD-<ref> [compliance]` | `docs/security/THREAT-MODEL-<ref>.md` → `SEC-` mitigations into step 6 |
| 4 | Estimate | `/estimate-generator SDD-<ref>` | `docs/estimation/EST-<ref>-<slug>.md` |
| 5 | Coding standards *(once per project)* | `/coding-standards-generator` | `docs/standards/CODING-STANDARDS.md` |
| 6 | Backlog and waves | `/backlog-generator <ref> [github]` | `docs/backlog/BACKLOG-<ref>-<slug>.md` (+ GitHub Issues after your go-ahead) |
| 7 | Spec, per issue, before coding | `/spec-generator TASK-NN.M` | `docs/specs/SPEC-<issue>-<slug>.md` (approve it before coding) |
| 7b | Sandbox / local environment *(for demos, PoCs and integration testing)* | `/sandbox-env-generator <purpose> [cloud \| local \| both]` | `infra/sandbox/<name>/` and/or `compose.yaml` + `.devcontainer/`, `scripts/sandbox-up/down`, `docs/environments/SBX-<name>.md` |
| 8 | Implement | Use the `software-engineer` agent, or code it yourself, following the spec and standards | Branch `feat/<issue>-<slug>`, tests per AC |
| 9 | Review | `/code-review-checker <PR>`, plus the built-in `/code-review` for bug hunting | `docs/reviews/REVIEW-<issue>-<n>.md` |
| 10 | Test plan *(optional, per release)* | `/test-plan-generator <ref>` | `docs/testing/TEST-PLAN-<ref>-<slug>.md` |
| 11 | Test cases *(optional; works with or without step 10)* | `/test-case-generator <ref> [scope] csv` | `docs/testing/TEST-CASES-<ref>-<slug>.md` (+ `.csv`) |
| 11b | Security review *(once code exists; with `signoff` before each release)* | `/security-review-generator [scope] [signoff]`, plus the built-in `/security-review` per PR | `docs/security/SECREVIEW-<YYYY-MM-DD>.md` → fixes into step 6; the gate feeds step 13 |
| 12 | Deployment runbook *(optional; Lite for auto-deploy)* | `/deployment-runbook-generator <version>` | `docs/release/RUNBOOK-<version>-<slug>.md` |
| 13 | Release readiness (go/no-go) | `/release-readiness-checker <version>` | `docs/release/RELEASE-READINESS-<version>.md` (+ draft GitHub release after your go-ahead) |
| 13b | Handover pack *(end of engagement or major release)* | `/handover-pack-generator <ref> [audiences]` | `docs/handover/HANDOVER-<ref>.md` (one document: checklist, operations/admin/user guides, training outline, known issues; `separate` for a folder of files) |
| 14 | Incident review *(when incidents happen)* | `/incident-rca-generator <incident>` | `docs/incidents/INC-<YYYYMMDD>-<slug>.md` → action items back into steps 2–12 |
| 15 | Health review *(periodic, e.g. per release or monthly)* | `/health-review-generator` | `docs/health/HEALTH-<YYYY-MM-DD>.md` → findings back into the owning step |
| 16 | Cost review *(periodic, or before go-live)* | `/cost-review-generator [cloud]` | `docs/cost/COST-<YYYY-MM-DD>.md` → backlog items; NFR/ADR trade-offs back to the owner |
| 17 | Change request *(whenever scope changes are asked for)* | `/change-request-generator <request> [docx]` | `docs/changes/CHG-<nn>-<slug>.md` + `docs/changes/CHANGE-LOG.md` → after approval, revise SoW/BRD/SDD/EST/BACKLOG |
| 18 | Status report *(weekly or per milestone)* | `/status-report-generator [period] [both] [docx]` | `docs/status/STATUS-<YYYY-MM-DD>.md` + `-client.md` (+ `.docx`) |

Every document has an Approvals table. Once approved, its IDs are permanent: later revisions append new IDs and mark dropped ones `Withdrawn`.

## Index

### Skills

| Phase | Skill | Invoke with | What it does | Consumes → Produces |
|---|---|---|---|---|
| 00 Discovery | [discovery-brief-generator](phases/00-discovery/skills/discovery-brief-generator/SKILL.md) | `/discovery-brief-generator <initiative \| notes/emails/tickets/docs \| text> [detail: brief \| standard \| full]` | Interviews you (live) or writes an interview guide for a customer, and analyses notes, emails, tickets and docs into one crisp Discovery Brief: goals, personas, workflows, pain points, constraints, metrics, requirement candidates, assumptions and open questions | Raw inputs + interviews → `docs/discovery/DISC-<slug>.md` (+ `-interview-guide.md`) |
| 00 Discovery | [sow-generator](phases/00-discovery/skills/sow-generator/SKILL.md) | `/sow-generator <ref or inputs> [scoping \| sow] [docx] [detail: brief \| standard \| full]` | Agency → client scoping document (ranges, options) or firm Statement of Work: objectives, scope in/out, explicit assumptions, deliverables with acceptance criteria, milestones, client responsibilities, governance, change control; no pricing, no invented dates/SLAs, no legal clauses; optional .docx | DISC (+ BRD/SDD/EST/BACKLOG or RFP) → `docs/scoping/SOW-<ref>-<slug>.md` |
| 00 Discovery | [environment-intake-generator](phases/00-discovery/skills/environment-intake-generator/SKILL.md) | `/environment-intake-generator <ref> [inputs] [landscape \| questionnaire \| both] [detail: brief \| standard \| full]` | Customer technical landscape: systems and owners, data sources, identity and access items with lead times and what they gate, confirmed limits, environments, tooling, conflicts between sources; questionnaire grouped by who answers; never stores credentials or probes systems | Emails + diagrams + policies + interview → `docs/discovery/LAND-<ref>-<slug>.md` (+ questionnaire) |
| 00 Discovery | [change-request-generator](phases/00-discovery/skills/change-request-generator/SKILL.md) | `/change-request-generator <request> [refs] [docx] [record decision …] [detail: brief \| standard \| full]` | Classifies each ask against the agreed SoW/BRD (new scope, clarification, defect, scoped option); for new scope, options with effort ranges from the estimate's anchors, affected milestones, client dependencies, risks and documents to revise; stays Proposed until a named decider's decision is recorded; no pricing; change log | Request + SOW + BRD + SDD + EST + BACKLOG → `docs/changes/CHG-<nn>-<slug>.md` (+ `.docx`) |
| 00 Discovery | [codebase-map-generator](phases/00-discovery/skills/codebase-map-generator/SKILL.md) | `/codebase-map-generator [repo path] [deep: <paths> \| initiative ref] [since: 12 months] [detail: brief \| standard \| full]` | As-is map of an existing repository, read-only: CMP/DS/INT/DEP inventory with a file citation and Confirmed/Inferred on each, container diagram and runtime flows, onboarding guide (Unverified until run), HOT- risks from git churn × size (bundled script), untested areas, unsupported runtimes and doc-versus-code contradictions, domain glossary as named in code; whole repo at component level, deep-dive on named paths; no per-person stats, no secrets | Repo + git history (+ LAND, DISC) → `docs/discovery/CODEMAP-<repo>.md` |
| 01 Requirements | [brd-generator](phases/01-requirements/skills/brd-generator/SKILL.md) | `/brd-generator <issue \| ticket \| file \| DISC path [CAND-xx …] \| text> [detail: brief \| standard \| full] [separate]` | Turns a GitHub issue, Jira/ADO ticket, requirement file, pasted text or a Discovery Brief into **one** traceable BRD (candidates become capabilities; the domain model is written once); implementation detail from the source is parked in a "Design inputs from source" appendix for the design phase | Raw requirement + project context → `docs/requirements/brd/BRD-<ref>-<slug>.md` |
| 01 Requirements | [prototype-generator](phases/01-requirements/skills/prototype-generator/SKILL.md) | `/prototype-generator <DISC \| BRD \| SDD path or ref> [clickable \| poc] [name] [scope: CAND-xx / US-xx …] [stack] [timebox] [detail: brief \| standard \| full]` | Throwaway prototype in the project's stack (or a fast default): `clickable` front-end with synthetic data, or a thin `poc` slice with one real integration and measurable success criteria; "not production" banner and FAKE- list; one PROTO document with scope traced to CAND/US/FR IDs, demo script, PoC results (Not run until measured) and findings routed to BRD/SDD/CHG. Installs and runs only after your go-ahead; deploys only on a separate go-ahead; never real customer data | DISC / BRD / SDD (+ LAND, codebase) → `prototypes/<name>/` + `docs/prototypes/PROTO-<name>.md` |
| 02 Design | [design-doc-generator](phases/02-design/skills/design-doc-generator/SKILL.md) | `/design-doc-generator <BRD path or ref \| issue \| ticket \| file \| text> [detail: brief \| standard \| full]` | Turns a BRD (or raw requirement) into a Solution Design Document: architecture, ADRs, data model, states, rule enforcement, interfaces and flows, traced to every BRD ID | BRD (+ codebase) → `docs/design/SDD-<ref>-<slug>.md` |
| 02 Design | [api-design-generator](phases/02-design/skills/api-design-generator/SKILL.md) | `/api-design-generator <SDD ref> [audience] [gateway] [detail: brief \| standard \| full]` | Publishes the SDD's interfaces as an API: design doc (consumers, auth and key rotation, rate limits, Problem Details error catalogue, versioning/deprecation, idempotency, pagination, webhooks, gateway notes) + valid OpenAPI 3.1 spec; domain names kept, no invented limits | SDD + BRD (+ EST) → `docs/api/API-<ref>-<slug>.md` + `docs/api/openapi/<name>.yaml` |
| 02 Design | [data-mapping-generator](phases/02-design/skills/data-mapping-generator/SKILL.md) | `/data-mapping-generator <source> <target> [csv] [detail: brief \| standard \| full]` | Source-to-target field mapping with transform and cleansing rules, complete value maps, sensitivity, lossy flags, unmapped lists, data-quality and reconciliation checks, load order and cutover; undocumented codes and defaults left for the owner; CSV via bundled script | Schemas/samples + SDD/BRD (+ LAND) → `docs/data/MAP-<ref>-<slug>.md` (+ `.csv`) |
| 02 Design | [threat-model-generator](phases/02-design/skills/threat-model-generator/SKILL.md) | `/threat-model-generator <SDD path or ref> [BRD] [compliance: soc2 \| iso27001 \| gdpr \| hipaa \| pci \| none] [asvs: L1 \| L2 \| L3] [detail: brief \| standard \| full]` | STRIDE threat model of the design: assets and data classification, trust boundaries and data-flow diagram, TM- threats traced to COMP/FLOW/API/ADR IDs, existing controls credited, SEC- mitigations as backlog items, residual risks with who accepts them; OWASP ASVS always, compliance frameworks only when named; never tests or scans | SDD + BRD (+ API, LAND) → `docs/security/THREAT-MODEL-<ref>.md` |
| 02 Design | [estimate-generator](phases/02-design/skills/estimate-generator/SKILL.md) | `/estimate-generator <SDD path or ref \| design doc / diagram> [detail: brief \| standard \| full]` | Turns an SDD into a story-point work breakdown, a velocity-based delivery forecast, an infrastructure cost estimate (cloud or on-prem) and a delivery risk assessment, covering every design element | SDD (+ BRD) → `docs/estimation/EST-<ref>-<slug>.md` |
| 03 Development | [coding-standards-generator](phases/03-development/skills/coding-standards-generator/SKILL.md) | `/coding-standards-generator [project path \| area \| update] [detail: brief \| standard \| full]` | Writes the project's coding standards from its real code and tool configs (naming, structure, errors, logging, security, testing, Git/PR, DoR/DoD, review checklist), each rule with an ID and origin | Codebase (+ SDD stack) → `docs/standards/CODING-STANDARDS.md` |
| 03 Development | [backlog-generator](phases/03-development/skills/backlog-generator/SKILL.md) | `/backlog-generator <ref or BRD/SDD/EST paths> [github] [detail: brief \| standard \| full]` | Turns BRD + SDD + estimate into INVEST stories with typed half-day tasks (FE/BE/DB/E2E/INFRA/SPIKE), 2–4 ACs each, and a wave plan (dependencies, parallel lanes, critical path, exit criteria); optional GitHub Issues after preview + go-ahead | BRD + SDD + EST → `docs/backlog/BACKLOG-<ref>-<slug>.md` |
| 03 Development | [spec-generator](phases/03-development/skills/spec-generator/SKILL.md) | `/spec-generator <issue ID \| GitHub #>` | Writes a short technical spec for one issue before coding — files to change, interfaces, edge cases, applicable STD- rules, a test per AC — checked against the real code and SDD; coding starts only once it's Approved | Issue + SDD + standards + code → `docs/specs/SPEC-<issue-id>-<slug>.md` |
| 03 Development | [code-review-checker](phases/03-development/skills/code-review-checker/SKILL.md) | `/code-review-checker <PR # \| branch \| diff> [issue] [spec]` | Reviews a change against its issue ACs, approved spec, coding standards and scope; AC verification table, findings (Blocker/Major/Minor/Nit, citing STD- IDs), verdict; pairs with built-in `/code-review` for bug hunting | PR + issue + spec + standards → `docs/reviews/REVIEW-<issue-id>-<n>.md` |
| 03 Development | [api-integration-generator](phases/03-development/skills/api-integration-generator/SKILL.md) | `/api-integration-generator <OpenAPI \| docs URL \| description> [scope] [contract-only] [detail: brief \| standard \| full]` | Integrates a third-party or legacy API: an approved integration contract (only needed endpoints, every fact sourced, unknowns explicit), then idiomatic code in the project's language — types, client with timeouts/idempotent retries, OAuth/API-key auth, verified webhook handlers, mocked tests; never invents endpoints or calls the live API | Spec/docs/description + SDD + standards → `docs/integrations/INT-<provider>.md` + code |
| 03 Development | [sandbox-env-generator](phases/03-development/skills/sandbox-env-generator/SKILL.md) | `/sandbox-env-generator <demo \| poc \| integration> [cloud \| local \| both] [aws \| azure \| gcp] [expires]` | Short-lived cloud sandbox (Terraform or AWS CDK, following the project) and/or local dev (Compose + devcontainer) sized from the SDD and landscape: smallest sizes, isolated, private data stores, owner/expiry tags, budget alert, scheduled teardown (off until enabled), secrets by reference, synthetic seed data, pinned versions; read-only validate, plan after go-ahead, never applies | SDD + EST + LAND + existing IaC → `infra/sandbox/<name>/`, `compose.yaml`, `docs/environments/SBX-<name>.md` |
| 04 Testing | [test-plan-generator](phases/04-testing/skills/test-plan-generator/SKILL.md) | `/test-plan-generator <ref \| BRD/SDD/BACKLOG paths> [detail: brief \| standard \| full]` | Release test plan: scope, risk-based strategy and depth, test levels, NFR testing (only where required, targets never invented), environments and synthetic test data, entry/exit criteria per wave and for release, defect management, schedule | BRD + SDD + EST + BACKLOG + standards → `docs/testing/TEST-PLAN-<ref>-<slug>.md` |
| 04 Testing | [test-case-generator](phases/04-testing/skills/test-case-generator/SKILL.md) | `/test-case-generator <ref> [scope] [csv]` | Detailed TC- cases by systematic design (AC-based, partitions, boundaries, decision tables, valid/invalid state transitions, SDD errors, NFR checks) with coverage matrix; CSV export (generic/TestRail/Xray) via bundled script | BRD + SDD + plan + BACKLOG → `docs/testing/TEST-CASES-<ref>-<slug>.md` (+ `.csv`) |
| 04 Testing | [security-review-generator](phases/04-testing/skills/security-review-generator/SKILL.md) | `/security-review-generator [project] [scope: code \| deps \| iac \| ci \| all] [signoff] [threat model] [compliance] [scanners: yes \| no] [detail: brief \| standard \| full]` | Whole-repo security review: code, secrets, dependencies, IaC and cloud config, CI/CD; installed scanners run locally only after your go-ahead (others Not checked); SF- findings with evidence, OWASP mapping and fixes, secrets redacted; TM- items verified; with `signoff`, a Go / Go with conditions / No-go gate read by release readiness. Never exploits, probes live systems or changes code | Repo + IaC + CI + threat model + NFRs → `docs/security/SECREVIEW-<YYYY-MM-DD>.md` |
| 05 Deployment | [release-readiness-checker](phases/05-deployment/skills/release-readiness-checker/SKILL.md) | `/release-readiness-checker <version> [evidence]` | Evidence-based go/no-go: checks exit criteria (test plan's or defaults) against test results, CI, defects, reviews, approvals and the runbook; nothing is Met without proof; user-facing + internal release notes; draft GitHub release only after go-ahead | Results + defects + reviews + approvals + merged PRs → `docs/release/RELEASE-READINESS-<version>.md` |
| 05 Deployment | [deployment-runbook-generator](phases/05-deployment/skills/deployment-runbook-generator/SKILL.md) | `/deployment-runbook-generator <version> [env] ['change request']` | Runbook sized Lite (auto-deploy) or Full (migrations, infra, on-prem): pre-checks, ordered steps each with verify + rollback, irreversible steps guarded, env vars by name, smoke checks traced to TCs, rollback triggers, hypercare, comms, optional change request; never executes | SDD + EST + BACKLOG (+ tests) → `docs/release/RUNBOOK-<version>-<slug>.md` |
| 05 Deployment | [handover-pack-generator](phases/05-deployment/skills/handover-pack-generator/SKILL.md) | `/handover-pack-generator <ref or version> [ops \| admin \| user \| training \| all] [receiving team] [separate]` | Handover pack for the receiving team: operations guide (environments, config by name, sourced procedures, monitoring, backups, limits, troubleshooting), admin and user guides, training outline, known issues, access-and-ownership checklist with sign-off; only built-and-verified features; no secrets; no invented SLAs, contacts or steps | SDD + runbook + readiness + tests + incidents + LAND + SOW → `docs/handover/HANDOVER-<ref>.md` (one document; `separate` for a folder) |
| 06 Maintenance | [incident-rca-generator](phases/06-maintenance/skills/incident-rca-generator/SKILL.md) | `/incident-rca-generator <incident> [evidence paths] [detail: brief \| standard \| full]` | Blameless post-mortem: evidence-cited timeline, impact counted (or TBD), causal chain with each link confirmed or a labelled hypothesis, contributing factors, lifecycle gaps, typed and owned action items traced back to TCs/ADRs/runbook/alerts; secrets and PII redacted | Notes + logs + chat + deploy history → `docs/incidents/INC-<YYYYMMDD>-<slug>.md` |
| 06 Maintenance | [health-review-generator](phases/06-maintenance/skills/health-review-generator/SKILL.md) | `/health-review-generator [project] [drift \| deps] [detail: brief \| standard \| full]` | Periodic health review: documentation drift (docs vs code and vs each other, stale statuses, broken traces; planned work kept separate) and read-only dependency/security audits, as a prioritised, evidence-cited findings register with backlog items | Codebase + lockfiles + docs/ → `docs/health/HEALTH-<YYYY-MM-DD>.md` |
| 06 Maintenance | [cost-review-generator](phases/06-maintenance/skills/cost-review-generator/SKILL.md) | `/cost-review-generator [project] [aws \| azure \| gcp] [scope] [account data] [detail: brief \| standard \| full]` | Cloud cost review from code, IaC and docs: compute, storage, data transfer, query patterns, logging/telemetry; every saving checked against NFRs/ADRs (conflicts become trade-offs), amounts only from dated sources (else TBD); provider MCP/CLI data read-only and only after go-ahead; never changes resources | Code + IaC + BRD NFRs + SDD + EST → `docs/cost/COST-<YYYY-MM-DD>.md` |
| 06 Maintenance | [status-report-generator](phases/06-maintenance/skills/status-report-generator/SKILL.md) | `/status-report-generator [period] [inputs] [client \| internal \| both] [docx] [detail: brief \| standard \| full]` | Weekly or milestone status from evidence (issues, PRs, git log, change log, incidents, reviews): reasoned RAG, milestones planned vs forecast, done/in progress/blocked, issues, risks, decisions needed, client actions, follow-up; client-safe version with withheld items listed; nothing done without evidence; never sends | Backlog + SOW + GitHub + docs/ → `docs/status/STATUS-<YYYY-MM-DD>.md` + `-client.md` (+ `.docx`) |

### Agents

| Phase | Agent | Invoke with | Role |
|---|---|---|---|
| 00 Discovery | [discovery-analyst](phases/00-discovery/agents/discovery-analyst.md) | Ask for it by name, e.g. "use the discovery-analyst agent to interview me about the booking app" | Runs discovery interviews and produces Discovery Briefs and environment Landscapes following `discovery-brief-generator` and `environment-intake-generator` |
| 00 Discovery | [engagement-manager](phases/00-discovery/agents/engagement-manager.md) | Ask for it by name, e.g. "use the engagement-manager agent to draft the SoW for MoveWell" | Turns discovery (and later the BRD and estimate) into a scoping doc, then a firm SoW; assesses change requests and writes status reports; following `sow-generator`, `change-request-generator` and `status-report-generator` |
| 00 Discovery | [codebase-cartographer](phases/00-discovery/agents/codebase-cartographer.md) | Ask for it by name, e.g. "use the codebase-cartographer agent to map the customer's repo" | Maps an unfamiliar repository into a cited as-is architecture, onboarding guide, hotspots and glossary following `codebase-map-generator`; read-only, trusts code over docs |
| 01 Requirements | [requirements-analyst](phases/01-requirements/agents/requirements-analyst.md) | Ask for it by name, e.g. "use the requirements-analyst agent to create a BRD for #14" | Analyses incoming requirements and produces BRDs following `brd-generator` |
| 01 Requirements | [prototype-builder](phases/01-requirements/agents/prototype-builder.md) | Ask for it by name, e.g. "use the prototype-builder agent to mock up booking for Thursday's demo" | Builds clickable prototypes and PoCs following `prototype-generator`, runs the demo loop and routes findings back into the BRD or SDD |
| 02 Design | [solution-architect](phases/02-design/agents/solution-architect.md) | Ask for it by name, e.g. "use the solution-architect agent to design BRD-42" | Designs solutions from BRDs and produces SDDs following `design-doc-generator` |
| 02 Design | [api-architect](phases/02-design/agents/api-architect.md) | Ask for it by name, e.g. "use the api-architect agent to design the partner API for BRD-112" | Designs published APIs (OpenAPI + policies) following `api-design-generator` |
| 02 Design | [estimation-analyst](phases/02-design/agents/estimation-analyst.md) | Ask for it by name, e.g. "use the estimation-analyst agent to estimate SDD-42" | Estimates designs (effort in story points, infra cost, delivery risk) following `estimate-generator` |
| 02 Design | [security-assessor](phases/02-design/agents/security-assessor.md) | Ask for it by name, e.g. "use the security-assessor agent to threat-model SDD-42" or "… to security-review the repo before v1.2" | Threat models (design), whole-repo security reviews and the release security gate, following `threat-model-generator` and `security-review-generator`; read-only, scanners only after go-ahead, never attacks anything or copies secrets |
| 03 Development | [delivery-planner](phases/03-development/agents/delivery-planner.md) | Ask for it by name, e.g. "use the delivery-planner agent to plan the backlog for BRD-42" | Sets up coding standards and plans INVEST backlogs and waves following `coding-standards-generator` and `backlog-generator` |
| 03 Development | [software-engineer](phases/03-development/agents/software-engineer.md) | Ask for it by name, e.g. "use the software-engineer agent to pick up TASK-07.1" | Spec first (waits for approval), then implements to the standards with a test per AC, and prepares the PR for review |
| 03 Development | [code-reviewer](phases/03-development/agents/code-reviewer.md) | Ask for it by name, e.g. "use the code-reviewer agent to review PR #32" | Independent, read-only review following `code-review-checker` |
| 03 Development | [integration-engineer](phases/03-development/agents/integration-engineer.md) | Ask for it by name, e.g. "use the integration-engineer agent to integrate the ParcelHub API" | Contract-first API integrations and source-to-target data mappings following `api-integration-generator` and `data-mapping-generator`; treats docs and data as untrusted; never calls live APIs or databases |
| 03 Development | [environment-engineer](phases/03-development/agents/environment-engineer.md) | Ask for it by name, e.g. "use the environment-engineer agent to spin up a demo sandbox for VEN-112" | Sandbox and local environments as code following `sandbox-env-generator`; validates read-only; never applies, deploys or destroys |
| 04 Testing | [qa-engineer](phases/04-testing/agents/qa-engineer.md) | Ask for it by name, e.g. "use the qa-engineer agent to plan and write tests for release 42" | Writes a test plan and/or systematic test cases with coverage and CSV export, following `test-plan-generator` and `test-case-generator` (each usable on its own) |
| 05 Deployment | [release-manager](phases/05-deployment/agents/release-manager.md) | Ask for it by name, e.g. "use the release-manager agent to check if v1.1.0 is ready" | Read-only evidence gathering, go/no-go reports, runbooks and handover packs; may create a draft GitHub release after go-ahead; never deploys |
| 06 Maintenance | [maintenance-engineer](phases/06-maintenance/agents/maintenance-engineer.md) | Ask for it by name, e.g. "use the maintenance-engineer agent to write the RCA for yesterday's outage" | Blameless incident reviews and periodic health reviews; read-only, never changes systems or dependencies |
| 06 Maintenance | [finops-analyst](phases/06-maintenance/agents/finops-analyst.md) | Ask for it by name, e.g. "use the finops-analyst agent to review our AWS costs" | Cloud cost reviews following `cost-review-generator`; read-only, account data only after go-ahead, never changes resources |

## Document size: detail levels

Documents are **complete but crisp**: each fact is stated once, requirements say *what* and *why* (the *how* goes to the design), and sections that don't apply are omitted instead of padded. Skills that write documents take a `detail` option and, if you don't give one, ask and recommend a level for your situation:

| Level | Use it for |
|---|---|
| `brief` | A demo, an internal or single-owner project, a small change, a quick first pass |
| `standard` (default) | Most work |
| `full` | A contract, a regulated or audited setting, a hand-off to an external team |

```
/brd-generator docs/discovery/DISC-booking.md detail: brief
```

- **One document per deliverable.** A Discovery Brief with several ready candidates becomes **one** BRD, with the shared domain model written once and a single ID numbering. Ask for `separate` only if the candidates really need separate BRDs.
- **Size check.** Skills run `scripts/doc_stats.py` before saving. You can run it yourself on any document: `python3 shared/scripts/doc_stats.py <doc.md> [<more.md>] --source <source.md>` shows words per section, terms defined in more than one document, and the size against the source.
- The rules are in [shared/templates/concise-writing.md](shared/templates/concise-writing.md). Every document-writing skill applies them. Most take `detail` (discovery, codebase map, BRD, SoW, environment intake, change request, prototype, design, threat model, security review, estimate, API, data mapping, standards, backlog, integration, test plan, handover, incident RCA, health review, cost review, status report). The single-purpose skills (spec, code review, sandbox environment, test cases, release readiness, runbook) apply the same rules at `standard` without a `detail` option.

## Explicit-only usage

These skills and agents are **opt-in**. They never run in the background of normal work:

- **Skills are manual-only.** Each `SKILL.md` sets `disable-model-invocation: true`, so Claude cannot start a skill on its own. It runs only when you type its slash command, e.g. `/brd-generator #14`. A request like "write the requirements for issue 14" won't start it unless you use the command.
- **Nothing goes outward without your go-ahead.** Creating GitHub Issues, posting review comments, pushing or committing all need your explicit confirmation, after a preview.
- **Agents run only when asked for.** Their descriptions tell Claude to delegate only when you name the agent or explicitly ask for its output, never on its own initiative.
- **Install them only in the projects that need them** (see [Installing and using the kit](#installing-and-using-the-kit)). A skill or agent that isn't installed in a project isn't available there at all.

For example, the requirements step accepts several kinds of input. Run these from inside the target project:

```
/brd-generator #14                                  # GitHub issue (fetched with gh)
/brd-generator https://github.com/org/repo/issues/14
/brd-generator PORT-27                              # Jira/ADO key, then paste the ticket when asked
/brd-generator docs/requirements/payments.md        # local file (.md, .txt, .docx, .pdf)
/brd-generator Visitors should be able to download my resume and I want to know how many do
```

## Repository layout

```
SDLC2.0-kit/
├── README.md            # this file: overview + index
├── CONTRIBUTING.md      # how to add a skill/agent, naming rules, eval expectations
├── install.sh           # link skills/agents into ~/.claude or a project's .claude
├── phases/
│   └── <NN-phase>/
│       ├── skills/<skill-name>/   # SKILL.md, references/, scripts/, evals/ (self-contained)
│       └── agents/<role>.md       # Claude Code subagent definitions
├── shared/
│   ├── templates/       # cross-phase templates (document control, glossary, API conventions)
│   └── scripts/         # helpers reused by several skills
└── workspaces/          # eval run outputs (gitignored)
```

## Installing and using the kit

Claude Code loads skills from `<project>/.claude/skills/` and agents from `<project>/.claude/agents/` (or from `~/.claude/` for every project). It only reads those folders on your machine, so this kit can live in its own private GitHub repo while the projects you use it in belong to any other account or organisation.

### 1. Get the kit (once)

Clone it somewhere permanent. The installed links point to this folder, so don't move it (if you do, re-run the install step):

```bash
git clone https://github.com/kashafb26/SDLC2.0-kit.git
```

### 2. Install it into a project

Run this from the kit folder. It links all 24 skills and 15 agents into the project's `.claude/`:

```bash
cd /path/to/SDLC2.0-kit
./install.sh --project /path/to/client-project --hide            # symlinks + keep them out of the project's git (recommended)
./install.sh --project /path/to/client-project --copy --hide     # copies instead (a snapshot; re-run to update)
./install.sh --project /path/to/client-project                   # install only, without hiding (see step 3)
```

`--hide` is what keeps the kit out of a client's repository; see step 3 for what it does. Start a new Claude Code session in the project, then run a command such as `/discovery-brief-generator`. In any project where you haven't installed the kit, the commands don't exist.

### 3. Keep the kit out of the client's repository

Installed skills and agents appear in the project as new, untracked files, so `git add -A` or `git add .` would commit them. With `--copy` that publishes their full text; with symlinks it publishes their names. If the project's repository belongs to a client or is shared, add **`--hide`** when you install. It adds the two folders to the project's **local exclude file** (`.git/info/exclude`), which is never committed or pushed. The script:
- is safe to run repeatedly (it never adds an entry twice) and leaves any other lines in the file alone;
- works for a project that lives in a subfolder of a bigger repository, and for git worktrees;
- warns, without failing, if the folder isn't a git repository;
- warns if kit files in `.claude/skills` or `.claude/agents` were already committed (hiding can't untrack them; the warning shows the fix).

`--hide` needs `--project`; a user-level install writes nothing inside any project, so there is nothing to hide.

To hide an existing install, or to do it by hand, run `./install.sh --project /path/to/client-project --hide` again, or:

```bash
cd /path/to/client-project
printf '.claude/skills/\n.claude/agents/\n' >> "$(git rev-parse --git-path info/exclude)"
```

Check it worked:

```bash
git status --short                                     # nothing listed for .claude/skills or .claude/agents
git check-ignore -v .claude/skills/brd-generator       # prints the exclude rule that matches
```

Good to know:
- The exclude file lives in your local copy of the project (`.git/info/exclude`). Run `--hide` again in every fresh clone of the project, and on every machine you use.
- It only hides the two kit folders. The project's own files, including its own `.claude/settings.json`, stay tracked as usual.
- Hiding doesn't remove files that were **already committed**. If that happened, run `git rm -r --cached .claude/skills .claude/agents` in the project and commit. The files stay in the git history, so ask for the history to be cleaned if the content is sensitive.
- The documents the skills write (under `docs/`) are normal project files, meant to be reviewed and committed. They can mention skill command names, for example "run `/sow-generator` next". Check them before sharing with a client if that matters.

### Alternative: install once for every project

```bash
./install.sh               # symlinks into ~/.claude, outside every project repository
./install.sh --uninstall   # remove those links
```

Because nothing is written inside any project, nothing can be committed by accident. This is the safest choice if you work across many client repositories. The commands then exist in every project, but they still run only when you type them.

### Updating

- **Symlink installs:** run `git pull` in the kit folder. Every project and your user-level install pick up the change; start a new Claude Code session.
- **`--copy` installs:** `git pull` in the kit folder, then re-run `./install.sh --project <dir> --copy`.

### Uninstalling

```bash
./install.sh --project /path/to/client-project --uninstall           # removes links that point into this kit
./install.sh --project /path/to/client-project --uninstall --hide    # also removes the two exclude entries
./install.sh --uninstall                                             # the same, for the user-level install
```

`--uninstall` only removes symlinks. For a `--copy` install, delete the kit's folders by name (run from the kit folder; this leaves any skills or agents of your own in place):

```bash
PROJECT=/path/to/client-project
for s in phases/*/skills/*/; do rm -rf "${PROJECT:?}/.claude/skills/$(basename "$s")"; done
for a in phases/*/agents/*.md; do rm -f "${PROJECT:?}/.claude/agents/$(basename "$a")"; done
```

Add `--hide` to the uninstall command (before or after deleting the copies) to remove the two exclude entries, or delete those two lines from `.git/info/exclude` yourself.

### Troubleshooting

| What you see | Cause and fix |
|---|---|
| `/some-command` isn't found | Start a new Claude Code session after installing, and check the project has `.claude/skills/<name>` |
| `skip … (exists and is not a symlink)` | A real folder or file with that name is already in the project's `.claude/`. Remove or rename it, then re-run the install |
| Commands stopped working after moving the kit folder | The links pointed to the old path. Re-run `./install.sh --project <dir>` from the new location |
| A project still shows the kit in `git status` | The exclude entries are missing in that clone. Run `./install.sh --project <dir> --hide` again |
| `--hide needs --project <dir>` | `--hide` only applies to a project install. Add `--project <dir>` |

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a new skill or agent.
