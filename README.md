# reusable-skills-and-agents
Common Skills and Agents to build AI applications following SDLC 2.0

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
00 Discovery ──Discovery Brief (GOAL/PER/WF/CAND IDs)──▶ 01 Requirements ──BRD (BR/FR/NFR/AC IDs)──▶ 02 Design
                                                              ▲                                          │
                                                              │                              SDD (COMP/ADR/API IDs)
                                                              │                                          ▼
06 Maintenance ◀──release notes, runbooks── 05 Deployment ◀──test results── 04 Testing ◀──── 03 Development
```

| Phase | Purpose | Typical artifacts |
|---|---|---|
| 00 Discovery | Understand the problem, users and goals before defining requirements | Discovery brief, interview guide, assumptions log |
| 01 Requirements | Understand and agree what to build | BRD, user stories, acceptance criteria |
| 02 Design | Decide how to build it, and estimate it | HLD/LLD, ADRs, API specs, estimate (story points, infra cost, delivery risk) |
| 03 Development | Plan and build it to standard | Coding standards, backlog and wave plan, specs, code, code reviews |
| 04 Testing | Prove it meets the requirements | Test plan, test cases |
| 05 Deployment | Ship it safely | Release notes, deploy checklist |
| 06 Maintenance | Keep it healthy | Incident RCA, tech-debt review |

## Index

### Skills

| Phase | Skill | Invoke with | What it does | Consumes → Produces |
|---|---|---|---|---|
| 00 Discovery | [discovery-brief-generator](phases/00-discovery/skills/discovery-brief-generator/SKILL.md) | `/discovery-brief-generator <initiative \| notes/emails/tickets/docs \| text>` | Interviews you (live) or writes an interview guide for a customer, and analyses notes, emails, tickets and docs into a Discovery Brief: goals, personas, workflows, pain points, constraints, metrics, requirement candidates, assumptions and open questions | Raw inputs + interviews → `docs/discovery/DISC-<slug>.md` (+ `-interview-guide.md`) |
| 01 Requirements | [brd-generator](phases/01-requirements/skills/brd-generator/SKILL.md) | `/brd-generator <issue \| ticket \| file \| text>` | Turns a GitHub issue, Jira/ADO ticket, requirement file or pasted text into a traceable Business Requirements Document grounded in the current codebase | Raw requirement + project context → `docs/requirements/brd/BRD-<ref>-<slug>.md` |
| 02 Design | [design-doc-generator](phases/02-design/skills/design-doc-generator/SKILL.md) | `/design-doc-generator <BRD path or ref \| issue \| ticket \| file \| text>` | Turns a BRD (or raw requirement) into a Solution Design Document: architecture, ADRs, data model, states, rule enforcement, interfaces and flows, traced to every BRD ID | BRD (+ codebase) → `docs/design/SDD-<ref>-<slug>.md` |
| 02 Design | [estimate-generator](phases/02-design/skills/estimate-generator/SKILL.md) | `/estimate-generator <SDD path or ref \| design doc / diagram>` | Turns an SDD into a story-point work breakdown, a velocity-based delivery forecast, an infrastructure cost estimate (cloud or on-prem) and a delivery risk assessment, covering every design element | SDD (+ BRD) → `docs/estimation/EST-<ref>-<slug>.md` |
| 03 Development | [coding-standards-generator](phases/03-development/skills/coding-standards-generator/SKILL.md) | `/coding-standards-generator [project path \| area \| update]` | Writes the project's coding standards from its real code and tool configs (naming, structure, errors, logging, security, testing, Git/PR, DoR/DoD, review checklist), each rule with an ID and origin | Codebase (+ SDD stack) → `docs/standards/CODING-STANDARDS.md` |
| 03 Development | [backlog-generator](phases/03-development/skills/backlog-generator/SKILL.md) | `/backlog-generator <ref or BRD/SDD/EST paths> [github]` | Turns BRD + SDD + estimate into INVEST stories with typed half-day tasks (FE/BE/DB/E2E/INFRA/SPIKE), 2–4 ACs each, and a wave plan (dependencies, parallel lanes, critical path, exit criteria); optional GitHub Issues after preview + go-ahead | BRD + SDD + EST → `docs/backlog/BACKLOG-<ref>-<slug>.md` |

### Agents

| Phase | Agent | Invoke with | Role |
|---|---|---|---|
| 00 Discovery | [discovery-analyst](phases/00-discovery/agents/discovery-analyst.md) | Ask for it by name, e.g. "use the discovery-analyst agent to interview me about the booking app" | Runs discovery interviews and produces Discovery Briefs following `discovery-brief-generator` |
| 01 Requirements | [requirements-analyst](phases/01-requirements/agents/requirements-analyst.md) | Ask for it by name, e.g. "use the requirements-analyst agent to create a BRD for #14" | Analyses incoming requirements and produces BRDs following `brd-generator` |
| 02 Design | [solution-architect](phases/02-design/agents/solution-architect.md) | Ask for it by name, e.g. "use the solution-architect agent to design BRD-42" | Designs solutions from BRDs and produces SDDs following `design-doc-generator` |
| 02 Design | [estimation-analyst](phases/02-design/agents/estimation-analyst.md) | Ask for it by name, e.g. "use the estimation-analyst agent to estimate SDD-42" | Estimates designs (effort in story points, infra cost, delivery risk) following `estimate-generator` |
| 03 Development | [delivery-planner](phases/03-development/agents/delivery-planner.md) | Ask for it by name, e.g. "use the delivery-planner agent to plan the backlog for BRD-42" | Sets up coding standards and plans INVEST backlogs and waves following `coding-standards-generator` and `backlog-generator` |

## Explicit-only usage

These skills and agents are **opt-in**. They never run in the background of normal work:

- **Skills are manual-only.** Each `SKILL.md` sets `disable-model-invocation: true`, so Claude cannot start a skill on its own. It runs only when you type its slash command, e.g. `/brd-generator #14`. A request like "write the requirements for issue 14" won't start it unless you use the command.
- **Agents run only when asked for.** Their descriptions tell Claude to delegate only when you name the agent or explicitly ask for its output, never on its own initiative.
- **Install them only in the projects that need them** (see below). A skill or agent that isn't installed in a project isn't available there at all.

Examples, from inside the target project:

```
/brd-generator #14                                  # GitHub issue (fetched with gh)
/brd-generator https://github.com/org/repo/issues/14
/brd-generator PORT-27                              # Jira/ADO key, then paste the ticket when asked
/brd-generator docs/requirements/payments.md        # local file (.md, .txt, .docx, .pdf)
/brd-generator Visitors should be able to download my resume and I want to know how many do
```

## Repository layout

```
reusable-skills-and-agents/
├── README.md            # this file: overview + index
├── CONTRIBUTING.md      # how to add a skill/agent, naming rules, eval expectations
├── install.sh           # link skills/agents into ~/.claude or a project's .claude
├── phases/
│   └── <NN-phase>/
│       ├── skills/<skill-name>/   # SKILL.md, references/, evals/ (self-contained)
│       └── agents/<role>.md       # Claude Code subagent definitions
├── shared/
│   ├── templates/       # cross-phase templates (document control, glossary)
│   └── scripts/         # helpers reused by several skills
└── workspaces/          # eval run outputs (gitignored)
```

## Installing

Claude Code loads skills from `<project>/.claude/skills/` (that project only) or `~/.claude/skills/` (every project), and agents from the matching `agents/` folders.

**Recommended: install per project.** That way the commands only exist where you need them:

```bash
./install.sh --project /path/to/my-app            # symlink into /path/to/my-app/.claude
./install.sh --project /path/to/my-app --copy     # copy instead (pins a snapshot; can be committed with the project)
./install.sh --project /path/to/my-app --uninstall
```

Then open Claude Code in that project and run `/brd-generator …`. In any other project the command doesn't exist.

**Optional: install for every project.** Only do this if you want the commands available everywhere. They still run only when you type them:

```bash
./install.sh               # symlink into ~/.claude
./install.sh --uninstall   # remove those links
```

Symlinks mean a `git pull` here updates every project that uses them. With `--copy`, the project keeps its own snapshot until you re-run the script. Start a new Claude Code session after installing.

See [CONTRIBUTING.md](CONTRIBUTING.md) to add a new skill or agent.
