---
name: health-review-generator
description: Run a periodic health review of a project and its SDLC documents — documentation drift (BRD/SDD/standards/backlog/tests/runbook vs the code and vs each other: stale statuses, contradictions, broken traces, documented-but-missing or built-but-undocumented behaviour) and dependency/security health (read-only audits for vulnerable, outdated or unmaintained packages and runtimes) — into a prioritised, evidence-cited findings register with backlog-ready recommendations. Optionally creates GitHub issues after preview and go-ahead. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /health-review-generator.
disable-model-invocation: true
argument-hint: "[project path] [scope: 'drift' | 'deps' | both] [ref or docs paths] [detail: brief | standard | full]"
---

# Health Review Generator

Find out where a project has quietly drifted. Its documents may no longer match the code or each other. Its dependencies may have aged into risk. The result is a short, prioritised list of fixes worth making, each one proven.

Drift is the failure mode of document-driven lifecycles. A design that says the form posts to a relay while the code still posts to Web3Forms will mislead the next spec, test or runbook written from it.

## Phase hand-off (SDLC 2.0 — 06 Maintenance)

- **Consumes:**
  - the codebase and its lockfiles, configs and CI;
  - the lifecycle documents under `docs/`: Discovery Brief, BRD, SDD, estimate, standards, backlog, specs, reviews, test plan and cases, readiness reports, runbooks, incident RCAs;
  - Git history.
- **Produces:** `docs/health/HEALTH-<YYYY-MM-DD>.md`, a register of findings (`HF-` IDs) with:
  - severity and effort;
  - recommended actions;
  - backlog-ready items.

  With your go-ahead, it also creates GitHub issues.
- **Next:** accepted findings go back into the lifecycle:
  - a document revision (via the skill that owns that document);
  - a backlog item;
  - a dependency upgrade task.

  The next review checks whether earlier findings and incident action items (`AI-`) were resolved.

## Ground rule: don't assume, ask

1. **Ask before assuming** the review's scope: which documents are authoritative, which parts of the system are in scope, and whether "not built yet" is expected (planned work isn't drift).
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`) when you can't tell which side of a contradiction is right. Say who decides.
4. **Every finding shows its evidence:** both sides of a drift (document reference and code path or line), or the audit output. Without evidence it isn't a finding.

## Do not do this

- **Don't confuse planned with drifted.** If the backlog shows the work as not started or in progress, "the SDD describes `/api/contact` but the code doesn't have it" is *planned*, not drift. Check the status before you flag it, and report it as planned work rather than a defect.
- **Don't pick a winner in a contradiction.** When two documents, or a document and the code, disagree, show both sides and recommend who decides. Only call one side stale when the evidence is clear, for example a later approved decision that supersedes it.
- **Don't invent vulnerabilities.** CVE or advisory IDs, severities and fixed versions come only from audit tool output or the package registry. If the audit can't run (no network, no lockfile), say so and mark it `Not checked`. Never fill the gap from memory.
- **Don't change anything.** No upgrades, no `npm audit fix`, no installs that change lockfiles, and no document edits. Run read-only commands only.
- **Don't duplicate the built-in reviews.** For line-level code quality, security or simplification, recommend `/code-review`, `/security-review` or `/simplify` rather than reproducing them.
- **Don't pad the register.** Merge duplicates, group repeated instances under one finding with a count, and skip trivia. A short list of findings that matter beats a long list nobody acts on.
- **Don't create GitHub issues without an explicit go-ahead** after you've seen the preview.
- **One finding per issue.** A drift between two documents, or between a document and the code, is a single finding with both sides, not one per place it shows up.

## Checks

### A. Documentation drift

- **Status and version drift:**
  - documents marked Approved that are still drafts;
  - "Traces to" versions that no longer exist;
  - documents referring to others as missing when they exist, or the reverse.
- **Cross-document contradictions:**
  - BRD vs SDD (rules, states, ACs);
  - SDD vs standards (technology named);
  - backlog vs SDD;
  - test cases vs BRD (expected results);
  - runbook vs SDD (deploy steps, configuration).
- **Docs vs code:**
  - documented behaviour or configuration that isn't in the code, when the backlog says it's done;
  - code behaviour or configuration that isn't documented (new env vars, routes, dependencies);
  - documented env var names that differ from the code.
- **Broken traces:**
  - IDs referenced but not defined;
  - `Must` ACs with no test case;
  - completed backlog tasks with no review;
  - incident `AI-` items still open past their due date.

### B. Dependencies and security (read-only)

- **Vulnerabilities:** use the ecosystem's audit, e.g. `npm audit --json`, `pnpm audit`, `pip-audit` or `osv-scanner`. Only lockfile-based, non-mutating commands.
- **Outdated packages:** `npm outdated --json`, `pip list --outdated`. Separate major-version lag from minor.
- **Runtime and framework support:** e.g. Node, Python or framework versions past end of life. Cite the source.
- **Unmaintained or risky packages:** e.g. no release in years, deprecated (from registry metadata, if reachable). Also flag a dependency the standards' `STD-DEP-*` rules forbid.
- **Secrets hygiene, at file level only:** committed `.env` files, hard-coded key-like strings. For a deep check, recommend `/security-review`.

## Prioritisation

- **Severity:**
  - **High:** it will mislead or break work soon, or it's an exploitable vulnerability. Examples: a contradiction in a `Must` rule, a reachable High or Critical CVE, an end-of-life runtime in production.
  - **Medium:** a real risk or confusion, but not urgent.
  - **Low:** hygiene.
- **Effort:** S, M or L.
- **Order:** High severity with Small effort first.

## Workflow

### 1. Scope

Agree the scope: which project, which documents, which checks (drift, dependencies or both), and the reference version or release. Ask if it's unclear. Read every in-scope document in full, and the relevant code, configs and lockfiles.

### 2. Run the checks

Check drift by cross-referencing IDs, names, statuses and env vars across documents and code. Run the dependency checks read-only, and record the exact commands and whether they succeeded.

### 3. Turn issues into findings

For each issue, write an `HF-` finding with:
- its category;
- its evidence on both sides;
- its impact;
- its severity and effort;
- the recommended action;
- who decides;
- traces to the documents or IDs involved.

Group repeated issues under one finding.

### 4. Ask clarifying questions

Ask in one batch: which side is authoritative in each contradiction, whether gaps are planned work, and accepted risks. Then **wait for the answers**. If you can't ask, record the contradictions as open questions and don't resolve them.

### 5. Write the review

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/health-template.md`.

### 6. Check before saving

- **Evidence:** every finding has it. Drift findings show both sides.
- **Vulnerabilities:** none are invented. Audits that didn't run are marked Not checked.
- **Planned work:** it isn't reported as drift.
- **Changes:** nothing was modified.
- **Duplicates:** they're grouped.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save, and optionally create issues

- **Save:** default `docs/health/HEALTH-<YYYY-MM-DD>.md`. Create the folder if needed.
- **GitHub issues (only if you asked):**
  1. Show a preview of the High and Medium findings.
  2. Wait for an explicit go-ahead.
  3. Run `gh issue create`, labelled `health` plus the category, with the `HF-` ID in the body.
- **Commits:** don't commit unless asked.

### 8. Report back

- the path
- the findings count by category and severity
- the top five findings
- audits that couldn't run
- earlier findings or `AI-` items resolved or still open
- the open questions, with who decides
- suggested follow-ups (which skill revises which document, plus `/code-review` or `/security-review` for deeper checks)
- the document's word count
