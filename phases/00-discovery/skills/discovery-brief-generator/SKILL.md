---
name: discovery-brief-generator
description: Run product discovery for an initiative. Interview the user/customer and/or analyse meeting notes, emails, tickets, existing docs or text to extract goals, personas, workflows, pain points, constraints and success metrics into a Discovery Brief with an assumptions log, decision log and open questions. Can also produce an interview guide for a customer who isn't in the chat. Crisp by default: one document, each fact stated once, detail level brief, standard (default) or full. Run only when explicitly invoked with /discovery-brief-generator.
disable-model-invocation: true
argument-hint: "[initiative name | file paths (notes, emails, tickets, docs) | text] [detail: brief | standard | full]"
---

# Discovery Brief Generator

Understand an initiative before anyone writes requirements: who it's for, what problem it solves, how people work today, what success looks like, and what limits apply. The result is one **Discovery Brief**, saved as Markdown. It breaks the initiative into **requirement candidates**, each ready to become a capability in the BRD.

## Phase hand-off (SDLC 2.0 — 00 Discovery)

- **Consumes:** raw, unstructured inputs (meeting notes, emails, tickets, existing docs, pasted text) and interview answers from the user or customer.
- **Produces:** `docs/discovery/DISC-<initiative-slug>.md` with stable IDs: `SRC-` sources, `GOAL-` goals, `MET-` success metrics, `PER-` personas, `WF-` workflows, `PAIN-` pain points, `CON-` constraints, `CAND-` requirement candidates, `DEC-` decisions, `A-` assumptions, `Q-` open questions, `R-` risks. In guide mode it also produces `docs/discovery/DISC-<initiative-slug>-interview-guide.md`.
- **Next phase:** the candidates marked ready go to Requirements (01) together, as **one** BRD: `/brd-generator docs/discovery/DISC-<slug>.md` (name specific candidates, e.g. "CAND-02", to narrow it). Candidates are written so each can be scoped on its own, but they are not separate documents. The brief's glossary of the customer's own terms becomes the vocabulary of the BRD's Domain Model.
- **IDs are permanent once the brief is approved** (Approvals table). New interview rounds append IDs. Superseded findings are marked `Withdrawn`, not renumbered.

## Ground rule: don't assume, ask

Discovery exists to replace assumptions with evidence, so this rule is the core of the skill:

1. **Ask before assuming.** When anything about goals, users, workflows, constraints or success is unclear, ask: in the live interview, or as a question in the interview guide.
2. **Record every assumption** in the **Assumptions log** (`A-xx`), with its confidence and impact if wrong.
3. **Use Open Questions** (`Q-xx`) for anything still unknown, saying **who** should answer it (which stakeholder or role).
4. **Every finding cites its evidence:** a source (`SRC-xx`) or an interview answer. A finding with no evidence is an assumption.

## Do not do this

- **Don't jump to solutions.** Discovery captures problems, needs, goals and constraints. When a stakeholder proposes a solution ("we need an app"), record it under **Ideas raised**, attributed to them, and capture the need behind it. Don't adopt the idea as a decision.
- **Don't replace the customer's words with yours.** Keep their names for things (roles, documents, steps, entities) and record them in the glossary. Downstream BRDs and designs will reuse this vocabulary.
- **Don't invent personas, metrics or targets.** A persona needs evidence. If you infer one, label it `Proto-persona (assumed)` and log the assumption. A metric without a stated baseline or target gets `TBD` and an open question. Never make up a number.
- **Don't resolve stakeholder conflicts yourself.** When people disagree, record each view with who holds it and the source, and raise an open question for the decision-maker.
- **Don't treat one voice as consensus.** Note whose view each finding is. Distinguish "the owner wants" from "users need".
- **Don't ask leading questions.** Ask "How do customers book today?", not "Customers find phone booking frustrating, right?"
- **Don't put unresolved items under Out of Scope.** Only what a stakeholder explicitly excluded goes there. Anything undecided is an open question.
- **Don't copy personal data.** Inputs often contain customers' names, phone numbers, emails or health and financial details. Refer to people by role ("a returning patient"). Keep only what the discovery needs, and never copy contact details.

## Workflow

### 1. Gather and read all inputs

**Read every input in full before concluding anything:** each file, every email in a thread, every ticket and every comment. Assign each a source ID (`SRC-01`…) with type, date and participants (by role).

| Input | How to read it |
|---|---|
| Local files | `.md`/`.txt`/`.csv`: read directly. `.docx`: `pandoc -t markdown <file>`. `.pdf`: `pdftotext -layout <file> -`. `.eml`: read headers and body. |
| GitHub issues | `gh issue view <n> --comments` (or `gh issue list --label <x> --json ...` for a set). |
| Jira / ADO, Confluence, Drive | Use an MCP tool if available. Otherwise ask the user to paste or export. |
| Pasted text | Use as-is. |

**If you can't access an input, ask for it.** Don't proceed on a partial set without saying so.

If the project has a codebase or docs, skim them for context (what exists today), but discovery is about the business, not the code.

### 2. Extract a first picture

From the inputs, draft findings for each area, each with evidence: context and problem, pain points, goals, success metrics, stakeholders, personas, current workflows, constraints, explicit scope statements, ideas raised, decisions already made, and the customer's terminology.

Then do a **gap check** against the coverage areas in `references/interview-guide.md`. Mark each area as *covered* (with evidence), *partial* or *missing*. Missing and partial areas, plus conflicts and vague statements, are what the interview is for.

### 3. Interview

Pick the mode from the situation, and ask the user if it's unclear:

**Live mode** (the person with the answers is in the chat, e.g. the user is the customer or product owner):
- Ask in **rounds of 3–6 questions**, highest-impact gaps first. Open questions get free text; questions with clear options use AskUserQuestion if it's available.
- Ask open, non-leading questions, and probe for specifics: examples, frequencies, numbers, who does what.
- After each round, **play back** a short summary of what you understood ("So far: …. Did I get that right?") and fix misunderstandings before moving on.
- Continue while the answers still change the picture. Usually 2–4 rounds is enough. Stop earlier if the user asks. Ask nothing the inputs already answer clearly.
- Answers become evidence. Record each interview round as a source (`SRC-xx`: round, date, role) and cite it. Only an answer that changes scope, priority, the solution, a constraint or the approach also becomes a decision.
- **Detail level:** if the user didn't give `detail:`, ask it with your first round and recommend one: `brief` for a demo, internal or single-owner project or a small initiative; `standard` for most work; `full` for a contract, a regulated setting or a hand-off to an external team.

**Guide mode** (the answers sit with a customer or stakeholder who isn't in the chat, or the user asks for an interview guide):
- Write an interview guide following `references/interview-guide.md`: questions grouped by topic and by stakeholder, each linked to the open question (`Q-xx`) it resolves, with suggested follow-up probes.
- Save the brief as it stands (with open questions) plus the guide. When the user brings answers back, update the brief as a revision (step 6).

**If you can't ask at all** (e.g. you're running as a non-interactive subagent): produce the brief and the interview guide, put every unresolved gap in Open Questions and Assumptions, and say so in your report.

### 4. Synthesise

- Structure the findings into the template's sections. Merge duplicates and keep the strongest evidence for each.
- Mark the confidence of each persona and of key findings: `Evidence` (multiple sources or a direct statement), `Single source`, or `Assumed`.
- Break the initiative into **requirement candidates** (`CAND-xx`): coherent problem areas that will each become a capability in the BRD. For each, give the problem, affected personas, the goals it serves, evidence, open questions that block it, and its readiness (`Ready for BRD` or `Needs discovery`, with what's missing). Don't restate context shared by several candidates; state it once in the sections above and cite it.

### 5. Write the brief

Read `references/discovery-brief-template.md` and `references/concise-writing.md` and follow them: structure, conventions and the writing rules for the chosen detail level. Size the brief to the initiative. Omit sections with nothing to record and end with one `Omitted (not applicable): …` line. Use Mermaid flowcharts for current workflows only when a flow has more than about six steps. Keep the Decisions Log to decisions that change something, and leave out the interview record unless the user asks for it or the level is `full`.

**Before saving, check:**
- Every finding cites a source or interview answer, or is in the Assumptions log.
- No solution idea is presented as a decision, and nothing undecided sits in Out of Scope.
- Stakeholder conflicts appear as open questions, with each view attributed.
- The customer's terminology is preserved, and the terms a reader wouldn't know are in the glossary.
- Nothing is stated twice: shared context appears once, decisions and answers aren't repeated in several sections, and candidates don't restate the sections above them.
- **Size check:** run `python3 scripts/doc_stats.py <the brief>` and look at the section sizes. Any section above about 25% of the brief needs a reason.
- No personal contact details or unnecessary personal data were copied.

### 6. Save

- Default location: `docs/discovery/DISC-<initiative-slug>.md` (e.g. `docs/discovery/DISC-clinic-online-booking.md`). The interview guide goes in `docs/discovery/DISC-<initiative-slug>-interview-guide.md`. Create the folder if needed. Use the repo's convention or a path the user gives instead, if there is one.
- If the brief already exists, this is a new discovery round: confirm with the user, then update the same file. Bump the version, add a change-log row and the new sources and interview record, and keep existing IDs.
- Don't commit unless asked.

### 7. Report back

In chat, keep it short: the file path(s), a 2–3 sentence summary of the initiative, the requirement candidates with their readiness, the key assumptions not yet confirmed, and the top open questions with who should answer each. Suggest the next step: another interview round with a named stakeholder, or `/brd-generator docs/discovery/DISC-<slug>.md` for the candidates that are ready (one BRD covers them all). Don't paste the whole brief.
