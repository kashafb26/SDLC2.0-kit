# Contributing

## Core rule: don't assume, ask

Every skill and agent in this repo **must** follow this rule and spell it out in its own instructions (skills are self-contained, so don't just link here):

1. **Ask before assuming.** When something that affects the output (scope, behaviour, priority, acceptance, design choices) is unclear, ask the user clarifying questions and wait for the answers. Batch them, put the most important first, and give a suggested answer for each so the user can reply quickly.
2. **Record every assumption in an Assumptions section.** If the work proceeds on an assumption (the user said to continue, a question went unanswered, or the skill/agent can't ask, e.g. a non-interactive subagent), it must be listed in the output document's **Assumptions** section with its impact if wrong. Never hide an assumption inside the body of the output.
3. **Record unknowns in an Open Questions section.** Any detail that still needs further input goes in the output's **Open Questions** section, linked to the assumption used in the meantime.
4. **Never present invented specifics** (numbers, SLAs, dates, names, budgets) as facts.
5. **Report unconfirmed assumptions and top open questions** in the final chat reply.

Every document-producing skill's template must therefore include **Assumptions** and **Open Questions** sections, and its evals should include at least one vague or conflicting input that checks the rule is followed.

## Where things go

- A **skill** lives in `phases/<NN-phase>/skills/<skill-name>/`.
- An **agent** lives in `phases/<NN-phase>/agents/<role>.md`.
- Pick the phase whose artifact the skill *produces*. A skill that reads a BRD to write test cases belongs in `04-testing`.
- Put something in `shared/` only when two or more skills actually use it. Until then, keep it inside the skill.

## Naming rules

- Everything is kebab-case.
- Skills are named `<artifact>-<verb>`, e.g. `brd-generator`, `test-plan-generator`, `adr-writer`, `release-notes-generator`.
- Agents are named after a role, e.g. `requirements-analyst`, `solution-architect`, `qa-engineer`.
- The folder name must match the `name:` field in the frontmatter.

## Concise documents

Every skill that writes a document follows [shared/templates/concise-writing.md](shared/templates/concise-writing.md): **complete, but each fact stated once.** Length is not a goal, and cutting content is not the fix; saying it once, in the right document, is.

- **Detail levels:** the skill takes `detail: brief | standard | full` (default `standard`) and asks for it at intake, recommending one from the context.
- **One document per deliverable:** don't split by candidate, audience or section unless the user asks.
- **Phase boundary:** requirements say *what* and *why*; implementation detail goes to the design inputs, not into requirements.
- **Omit, don't pad:** drop sections that don't apply and list them on one `Omitted (not applicable)` line.
- **Size check:** copy `shared/scripts/doc_stats.py` into the skill's `scripts/` and `concise-writing.md` into its `references/` (skills are self-contained), and have the skill run the check before saving.
- **Evals:** include a word-count ceiling for a fixed input, so growth is caught.

## Skill structure

Skills must be **self-contained**: you can copy, symlink or package the folder on its own, with no `../shared` paths. If a skill needs a shared template, copy it into the skill's `references/`. When you change a shared file, update every copy (for example `security-standards.md` is copied into `threat-model-generator` and `security-review-generator`).

```
<skill-name>/
├── SKILL.md              # frontmatter (name, description) + instructions, ideally < 500 lines
├── references/           # docs/templates loaded on demand
├── scripts/              # optional deterministic helpers
└── evals/
    ├── evals.json        # test prompts + assertions
    ├── inputs/           # test input files referenced by evals.json
    └── grade.py          # optional: programmatic assertion checks
```

Every `SKILL.md` must:

1. Have a **description** that says what the skill does. Decide how it is triggered:
   - **Manual-only (default for this repo):** add `disable-model-invocation: true`. The skill runs only when the user types `/<skill-name>`, and Claude never starts it on its own. Add an `argument-hint` showing what to pass.
   - **Auto-triggered:** only when there's a clear reason. The description then decides when Claude uses the skill, so list the phrases users actually type.
2. Include a **Phase hand-off** section that states what it consumes from the previous phase and what it produces for the next, including which IDs it creates or references, so traceability holds across phases.
3. Implement the [core rule](#core-rule-dont-assume-ask): ask clarifying questions before producing output, and record assumptions and open questions in their own sections.
4. Explain *why* behind its rules rather than relying on all-caps MUST/NEVER.

## Agent structure

Agents are Claude Code subagent definitions: a Markdown file with YAML frontmatter (`name`, `description`, optionally `tools`, `model`) followed by the system prompt. An agent should name the skills it relies on rather than duplicating their instructions. Its prompt must still state the [core rule](#core-rule-dont-assume-ask) itself, because an agent may do work outside any skill.

## Eval expectations

Before a skill is merged:

- `evals/evals.json` has at least **3 realistic test prompts** that cover the different input types and at least one tricky case (e.g. conflicting or vague input). See the `brd-generator` evals for the format.
- Each eval has **objectively checkable assertions**. Prefer a `grade.py` over eyeballing.
- It has been run **with and without the skill** (use the `skill-creator` skill), and the results were reviewed by a human in the eval viewer.
- Run outputs go to `workspaces/<skill-name>-workspace/iteration-N/`. This folder is **gitignored**: commit `evals/` and its `inputs/`, never run outputs.
- Note the pass-rate delta and time/token cost in the PR description.

## Adding a new skill: checklist

- [ ] Folder at `phases/<NN-phase>/skills/<artifact>-<verb>/`
- [ ] `SKILL.md` with description, Phase hand-off section and instructions
- [ ] Core rule implemented: asks clarifying questions; output has Assumptions and Open Questions sections
- [ ] Concise by default: `detail` levels, each fact once, no "N/A" headings, size check run before saving (see Concise documents)
- [ ] `evals/evals.json` + `evals/inputs/`
- [ ] Evals run and reviewed; results kept in `workspaces/` (not committed)
- [ ] Row added to the index tables in `README.md`
- [ ] `./install.sh` picks it up (no changes needed if the layout is followed)
