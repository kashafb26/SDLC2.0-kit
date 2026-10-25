---
name: coding-standards-generator
description: Create or update a project's coding standards document (naming conventions, structure, error handling, logging, security, testing, Git/PR workflow, Definition of Ready/Done, code review checklist) derived from the project's existing code and tool configs, filling gaps from the language/framework's mainstream conventions. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /coding-standards-generator.
disable-model-invocation: true
argument-hint: "[project path (default: current) | focus area, e.g. 'naming' | 'update'] [detail: brief | standard | full]"
---

# Coding Standards Generator

Write down how code is written in this project: specific, checkable rules that developers, the spec and implementation steps, and the code reviewer can all follow and cite. Good standards **describe the project's real conventions** and fill only genuine gaps. They're not a generic style guide pasted on top of code that already does things differently.

## Phase hand-off (SDLC 2.0 — 03 Development)

- **Consumes:** the project's codebase and tool configs, plus the SDD's stack decisions (`docs/design/`) for anything not built yet.
- **Produces:** `docs/standards/CODING-STANDARDS.md`. Every rule has a stable ID (`STD-<AREA>-NN`, e.g. `STD-NAM-03`), so other documents can cite it.
- **Used by:** `backlog-generator` (Definition of Ready and Done), the spec step before coding (which standards apply), implementation (follow them), and code review (findings cite rule IDs).
- **Rule IDs are permanent once approved.** Changing a rule means a new version of it, with the old one marked `Superseded`. Note the change in the change log.

## Ground rule: don't assume, ask

1. **Ask before deciding** anything that's a real team choice: where the codebase is inconsistent, where mainstream conventions differ (e.g. default vs named exports), or where a new rule would force existing code to change.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`) for undecided points. Mark the affected rules `Proposed`.
4. **Every rule states its origin:**
   - `Enforced`: a tool config already enforces it (cite the file and rule).
   - `Observed`: the existing code consistently does it (cite example files).
   - `Baseline`: the language or framework's mainstream convention, filling a gap (cite the style guide).
   - `Decided`: the user chose it.

## Do not do this

- **Don't contradict the codebase silently.** If most files already follow a convention, that's the rule, even if you'd choose differently. If you think it's harmful, raise it as a question.
- **Don't write platitudes.** "Write clean code" or "use meaningful names" can't be checked. Every rule needs to be specific enough that a reviewer can say pass or fail, ideally with a short do/don't example.
- **Don't change the project.** Don't edit configs, add lint rules or rename files. Propose config changes in the Enforcement section for the user to apply.
- **Don't claim something exists when it doesn't.** If there are no tests, no CI or no linter, say so. Standards for them are `Proposed` and listed as open questions or recommendations.
- **Don't pad.** Cover what matters for this stack and team. A long list nobody reads protects nothing. Leave out sections that don't apply (e.g. database naming in a project with no database), with one line saying why.
- **Don't copy secrets** you find in code or configs into the document. Refer to them by name.
- **Don't restate tool configuration.** A rule enforced by a linter or formatter cites the config rule; explain it only where the config can't (the why, or an example).

## Workflow

### 1. Read the project

- **Configs and tooling:** linters and formatters (`eslint.config.*`, `.eslintrc*`, `.prettierrc*`, `ruff.toml`/`pyproject.toml`, `.editorconfig`, `checkstyle`…), `tsconfig`/`jsconfig`, the package manifest and its scripts, test setup, CI workflows, `.gitignore`, PR/issue templates, `CONTRIBUTING*`, `CLAUDE.md`, and existing docs in `docs/` (including the SDD for the planned stack).
- **Code sample:** read enough files across layers (UI components, routes and handlers, utilities, data access, tests) to see the real conventions:
  - file and folder naming
  - component, function, variable and constant naming
  - exports and imports
  - styling approach
  - state management
  - error handling
  - logging
  - comments
  - how config and env vars are read
- **Git:** recent branch names and commit messages (`git log --oneline -30`, `git branch -a`), if there's a repo.
- **Inconsistencies:** note where the code does the same thing two ways (e.g. `profile_img.png` and `profile-img.png`). These become questions.

### 2. Draft the rules by area

Use the areas in `references/standards-template.md`. For each area:

1. Take the `Enforced` and `Observed` conventions first.
2. Fill gaps with `Baseline` rules for the stack from `references/baselines.md`.
3. Flag `Inconsistent` areas as questions.

### 3. Ask clarifying questions

Ask in one batch, most impactful first: inconsistencies to resolve, real choices between conventions, and gaps such as the test framework, coverage target, branching model, commit convention and PR size. Give a recommendation for each. Use AskUserQuestion for questions with clear options if it's available. Then **wait for the answers**. Unanswered items keep the recommended rule as `Proposed`, with an assumption and an open question.

### 4. Write the document

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/standards-template.md`. Keep each rule to one or two lines plus an example where it helps.

### 5. Check before saving

- Every rule is specific, checkable, has an ID, and has an origin with evidence.
- No rule contradicts an `Enforced` config or `Observed` convention without a question.
- Things that don't exist yet (tests, CI, a database) are `Proposed`, not described as present.
- The DoR, DoD and review checklist refer to rule IDs rather than restating them.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 6. Save

- Default: `docs/standards/CODING-STANDARDS.md`. Create the folder if needed. Use an existing standards doc or path instead if the repo has one.
- If it already exists, update it: confirm with the user, bump the version, add a change-log row and keep rule IDs.
- Don't commit unless asked.

### 7. Report back

The path, the stack detected, the rule counts by origin (Enforced, Observed, Baseline, Proposed), the inconsistencies found and how they were resolved (or that they're open), suggested tool config changes, and the top open questions. Don't paste the document. Include the document's word count.
