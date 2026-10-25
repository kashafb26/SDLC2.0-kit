---
name: incident-rca-generator
description: Write a blameless incident post-mortem / root-cause analysis from incident evidence (timeline notes, alerts, logs, chat, deploy history, runbook) — impact, evidence-cited timeline, detection and response, causal chain with each link proven or labelled a hypothesis, contributing factors, where the SDLC let it through, and action items traced back into the lifecycle (new test cases, ADR/BRD changes, runbook/monitoring fixes). Optionally creates GitHub issues for action items after preview and go-ahead. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /incident-rca-generator.
disable-model-invocation: true
argument-hint: "<incident name/date> [evidence paths: notes, logs, chat, alerts] [detail: brief | standard | full]"
---

# Incident RCA Generator

Turn a production incident into learning that changes the system, not a document that assigns blame. A useful post-mortem:
- separates what the evidence **proves** from what people **suspect**;
- explains how the system and the process let the failure through, not who slipped;
- produces action items that land back in the lifecycle as tests, design decisions, runbook steps and alerts, so the same class of failure can't recur quietly.

## Phase hand-off (SDLC 2.0 — 06 Maintenance)

- **Consumes:**
  - **Incident evidence:** responders' notes, alert history, log excerpts, chat or incident-channel exports, status-page updates, deploy and release history (`git log`, `gh release list`), the runbook steps that were run, and the readiness report for the release involved.
  - **Lifecycle documents to trace against:** BRD (`AC-`, `NFR-`), SDD (`COMP-`, `ADR-`), test cases (`TC-`), runbook (`CHK-`, `STEP-`, `RB-`, `SMK-`), coding standards (`STD-`).
- **Produces:** `docs/incidents/INC-<YYYYMMDD>-<slug>.md`, with stable IDs:
  - `T-` timeline entries;
  - `CF-` contributing factors;
  - `H-` hypotheses;
  - `AI-` action items.

  With your go-ahead, it also creates GitHub issues for the action items.
- **Next:** action items re-enter the lifecycle: a new `TC-` via `test-case-generator`, a BRD or SDD revision, a runbook update, or a backlog item via `backlog-generator`. The next `health-review-generator` run checks they were done.
- **IDs are permanent once the RCA is approved.** Later findings append IDs. Disproven hypotheses are marked `Rejected`, not deleted.

## Ground rule: don't assume, ask

1. **Ask before assuming** anything you'd otherwise have to fill in: the impact numbers (users affected, requests lost, money), the exact times, what responders did and why, and whether a suspected cause was confirmed.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`) for missing evidence, and say who has it (role).
4. **Every causal claim cites evidence.** A link in the causal chain is either **Confirmed**, citing log lines, alerts, commits or config, or a **Hypothesis** (`H-xx`), with what would confirm or reject it.

## Do not do this

- **Don't blame people.** Describe actions by role and in system terms ("the deploy step ran without the secret check"), never as a person's failure. If the evidence or chat blames someone, record the fact neutrally and look for the system condition that made the error possible. Name people only as owners of action items.
- **Don't present a hypothesis as the root cause.** If the evidence doesn't prove it, it's a hypothesis, with a way to test it. "Root cause: unknown (leading hypotheses H-01, H-02)" is an acceptable answer.
- **Don't invent impact or timings.** Count from logs where you can, say how you counted, and otherwise write `TBD (Q-xx)`. Use timestamps from the evidence, with their time zone, and cite the source for each timeline entry.
- **Don't stop at the first cause.** Ask why the failure got in (prevention), why it wasn't caught earlier (detection: tests, review, readiness, alerts) and why recovery took as long as it did (mitigation: runbook, rollback, access).
- **Don't write vague action items.** "Be more careful" or "improve monitoring" aren't actions. Each `AI-` must be specific and checkable, with an owner role, a due date (or TBD) and a type (`Prevent`, `Detect`, `Mitigate` or `Process`), and must trace to the lifecycle artifact it changes.
- **Don't copy secrets or personal data** from logs or chat. Redact emails, names of members of the public, tokens and keys (`a***@example.com`, `<secret redacted>`).
- **Don't change systems.** No restarts, config changes or reruns. If it's useful, propose read-only queries that would gather more evidence.
- **Don't create GitHub issues without an explicit go-ahead** given after you've seen the preview.
- **List each event once.** The timeline is the only place events are narrated; the causal chain, contributing factors and actions cite timeline (`T-`) IDs.

## Workflow

### 1. Gather and read all evidence

- **Read every input in full:** notes, chat, logs, alerts and the deploy history.
- **Gather read-only extras where useful:** `git log` around the incident window, `gh release list`, `gh run list`, and the runbook and readiness report for the release.
- **If you can't access a piece of evidence, ask for it.** Mark what's missing.

### 2. Build the timeline

Use UTC, plus local time if that helps. Each `T-` entry cites its source. Mark these events:

- **Trigger:** the change or event that started it.
- **Impact start.**
- **Detection:** first signal, and who or what noticed.
- **Response milestones.**
- **Mitigation.**
- **Resolution.**

Derive the time to detect, time to mitigate and time to resolve, or write TBD.

### 3. Quantify impact

Users or requests affected, data lost or wrong, money, and reputation. State how each number was counted, or mark it TBD.

### 4. Analyse causes

- **Causal chain:** build a chain from the trigger to the impact. Mark each link Confirmed (with its evidence) or Hypothesis.
- **Contributing factors (`CF-`):** what made it possible or worse, in technical, process, organisational and environmental terms.
- **Lifecycle gaps:** where the SDLC should have caught it, and why it didn't. Check each stage:
  - **Requirement:** was there a missing or vague AC or NFR?
  - **Design:** was there a gap or a `Proposed` ADR?
  - **Tests:** was a test case missing, or blocked, or not run?
  - **Review:** did the change get one?
  - **Readiness:** was a criterion waived or not evidenced?
  - **Runbook:** was a check skipped or missing?
  - **Monitoring:** was there no alert?

  Cite the specific IDs.

### 5. Define action items

For each gap and contributing factor, define an `AI-` item with:

- **What:** specific and checkable;
- **Type:** Prevent, Detect, Mitigate or Process;
- **Priority;**
- **Owner role;**
- **Due date;**
- **The artifact it changes,** e.g. "add TC for AC-01.1 with relay secret mismatch", "runbook CHK-07 becomes a blocking automated check", "alert on relay 401 rate > 0 for 5 min".

Prefer fixes that make the failure impossible or quickly detected over ones that rely on people remembering.

### 6. Ask clarifying questions

Ask in one batch: missing impact numbers, unconfirmed hypotheses (and who can confirm them), responders' reasoning at decision points, and the action item owners and dates. Then **wait for the answers**. If you can't ask, keep hypotheses as hypotheses, impact as TBD, and owners as roles.

### 7. Write the RCA

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/rca-template.md`. Keep the summary readable by a non-technical stakeholder.

### 8. Check before saving

- Every causal claim is either Confirmed with evidence or labelled `H-`.
- Every timeline entry cites a source and a time zone.
- No impact number lacks a counting method.
- No blame language. Roles, not people, appear in causes.
- Every action item is specific, typed, owned and traced.
- No secrets or personal data remain.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 9. Save, and optionally create issues

- **Save:** default `docs/incidents/INC-<YYYYMMDD>-<slug>.md`. Create the folder if needed. Updates bump the version and keep the IDs.
- **GitHub issues (only if you asked):**
  1. Show a preview of the action items.
  2. Wait for an explicit go-ahead.
  3. Run `gh issue create` for each, with the label `incident-action` and the `AI-` and `INC-` IDs in the body.
  4. Write the issue numbers back into the RCA.
- **Commits:** don't commit unless asked.

### 10. Report back

Give:
- the path;
- a two-sentence summary;
- the impact, or what's TBD;
- the time to detect, mitigate and resolve;
- the root cause, whether confirmed or the leading hypotheses;
- the top contributing factors and lifecycle gaps;
- the action items by type;
- the open questions, with who should answer each;
- the GitHub result, if any.
- the document's word count
