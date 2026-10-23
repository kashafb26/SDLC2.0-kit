---
name: brd-generator
description: Turn a GitHub issue, Jira/Azure DevOps ticket, requirement file, pasted requirement text or a Discovery Brief into one crisp Business Requirements Document (BRD) grounded in the current project. A Discovery Brief with several candidates becomes a single BRD with the shared domain model written once. Detail level brief, standard (default) or full. Run only when explicitly invoked with /brd-generator.
disable-model-invocation: true
argument-hint: "[issue URL/#number | ticket key | file path | DISC path [CAND-xx …] | requirement text] [detail: brief | standard | full] [separate]"
---

# BRD Generator

Turn a raw requirement (an issue, ticket, file, pasted text or a Discovery Brief) into a clear, traceable Business Requirements Document saved as Markdown in the project repo. The BRD is as long as the requirement needs and no longer: every fact is stated once, and *how it will be built* is left to the design phase.

## Phase hand-off (SDLC 2.0 — 01 Requirements)

- **Consumes:** a raw requirement (GitHub issue, Jira/ADO ticket, file, pasted text) or a Discovery Brief (`DISC-`) and its ready candidates, plus the current project's README/docs/code.
- **Produces:** **one** `docs/requirements/brd/BRD-<ref>-<slug>.md` per initiative (a Discovery Brief's candidates become capabilities inside it, with one shared Domain Model and one ID numbering), with stable IDs (`BR-`, `FR-`, `NFR-`, `US-`, `AC-`, plus `TR-` transitions and `RULE-` business rules) and a Domain Model using the source's own entity names. Implementation detail the source states goes in its "Design inputs from source" appendix, which `design-doc-generator` reads. Downstream phases trace back to the IDs: design artifacts (HLD/LLD, ADRs, API specs, data models) reuse the Domain Model's names and cite the FR/NFR/RULE IDs they satisfy, and test cases cite the AC, TR and RULE IDs they verify.
- Because other documents reference them, **IDs are permanent once a BRD has been approved** (recorded in the Approvals table in Document Control). When revising, append new IDs and mark dropped ones `Withdrawn` rather than renumbering.

## Ground rule: don't assume, ask

A BRD is only useful if it's honest about what is known. Raw requirements are usually incomplete, and a guess written into a BRD looks exactly like a fact to the developer and tester who read it later. So:

1. **Ask before assuming.** When something that affects scope, behaviour, priority or acceptance is unclear, ask the user for clarification (step 4) instead of filling the gap yourself.
2. **Record every assumption.** If you proceed on an assumption (the user asked you to continue, couldn't answer, or you can't ask), it goes in the **Assumptions** section (`A-xx`) with its impact if wrong. An assumption must never appear only inside a requirement.
3. **Use Open Questions for anything still unknown.** Any detail that still needs a stakeholder's input goes in **Open Questions** (`Q-xx`), linked to the assumption used in the meantime, if any.

This matters more than filling every section.

## Do not do this

A BRD must represent the requirement as written, not a simpler version that's easier to document. These failure modes are easy to slip into, so check the draft against each one:

- **Don't replace the requirement's domain with your own interpretation.** Stay faithful to the domain model, entities and terminology the source defines. If it names specific entities, use those exact names everywhere in the BRD, never generic equivalents. If the requirement says *Booking*, write *Booking*, not *Reservation* or *Request*. Downstream design, code and tests will reuse the BRD's vocabulary, so a renamed entity spreads through every later phase.
- **Don't reduce a complex domain to a simple "catalogue + form" pattern** (a list of items plus a submission form) unless the requirement actually describes that.
- **Don't invent a simpler domain model because the requirement is complex.** Its entities, relationships, roles and variations must all appear in the BRD. Complexity earns more rows, not more prose: keep every item, in one compact row, defined once.
- **Don't drop explicit lifecycle states or business rules as "out of scope"** unless the requirement itself says so. Every state, transition and rule the source states (e.g. *Draft → Submitted → Approved → Cancelled*, "a Booking can't be cancelled within 24 hours of start") must be captured as requirements. If you think one should be deferred, ask the user (step 4) rather than deciding yourself.
- **Don't put unresolved items under Out of Scope.** Out of Scope lists only what the source or the user explicitly excluded. Anything undecided goes in **Open Questions** (with an assumption if you proceed on one), not Out of Scope. That includes an ambiguous term, a feature you think could wait, or a concept you're unsure how to model. Listing it as out of scope reads as a decision that nobody made.

- **Don't restate the Domain Model.** A requirement that only repeats a business rule or transition adds nothing. Each rule's *Check* column holds its test.
- **Don't write how it's built into the requirements.** Technologies, APIs, protocols, libraries, environment variables, file layouts and deployment steps are design. If the source states them, list each in one line under "Design inputs from source" (Appendix A). They stay in a requirement only where the source states them as a business constraint (for example "must run on AWS, Azure or GCP"), and then as a Constraint.
- **Don't split one initiative into several BRDs.** Several documents repeat the boilerplate and the shared domain model, and restart the numbering so `FR-01` means different things. Write one BRD; make separate BRDs only if the user asks (see step 6).
- **Don't pad.** No "N/A" headings, no sentence that restates its heading, no glossary entry for something the Domain Model already defines. Follow `references/concise-writing.md`.

If the source's domain model seems inconsistent or incomplete, raise it as a clarification question. Don't silently correct it.

## Workflow

### 1. Get the requirement source

**Read the requirement in full before writing anything.** That means the whole issue or ticket body, every comment, every attachment or linked spec you were given, and every page of a file. Details that change scope, entities or rules are often buried late in a comment thread or a document. A BRD written from a partial read will misrepresent the requirement.

Work out what the user gave you and fetch the full content:

| Source | How to get it |
|---|---|
| GitHub issue (URL, `#123`, "issue 123") | `gh issue view <number-or-url> --comments --json number,title,body,labels,comments,author,url,milestone,assignees` (add `--repo owner/name` if not inside the repo). Comments often contain clarifications or scope changes that override the original body — read them. |
| Jira / Azure DevOps ticket | Use a Jira/ADO MCP tool if one is available. Otherwise ask the user to paste the ticket (title, description, acceptance criteria, comments) or point to an export file. Don't guess ticket contents from a key alone. |
| Local file | `.md`/`.txt`: read directly. `.docx`: `pandoc -t markdown <file>` (or the docx skill). `.pdf`: `pdftotext -layout <file> -` (or the pdf skill). |
| Pasted text | Use as-is. |
| Discovery Brief (`docs/discovery/DISC-<slug>.md`) | Read it in full, then the original sources it lists (`SRC-` rows) that hold requirement detail. Candidates marked `Ready for BRD` are in scope; `CAND-xx` arguments narrow the set. A candidate marked `Needs discovery` is left out and noted in Open Questions, unless the user asks to include it. |

**If you can't access the source, ask for it.** This covers a URL that won't load, a private repo, `gh` not installed or authenticated, a Jira/ADO link without access, a file that can't be read, or an attachment you can't open. Tell the user what you couldn't access and why, then ask them to paste the content or provide an export. Don't continue with a partial source or reconstruct the content from its title or key.

Record the source reference (URL, ticket key, file path, `DISC-<slug>` with the candidates covered, or "provided in chat") — it goes in Document Control and makes the BRD traceable.

### 2. Gather project context (briefly)

The BRD should describe the requirement in terms of *this* project, not in a vacuum. Spend a few minutes, not an audit:

- Read `README*`, `CLAUDE.md`, and anything under `docs/` that looks relevant (product overview, architecture, existing BRDs).
- Check the manifest (`package.json`, `pyproject.toml`, `pom.xml`, …) for the stack and key integrations.
- Search the code for the area the requirement touches (grep for the feature's nouns) to learn **what exists today** — this feeds the "Current State" and "Impact" sections and often reveals constraints (e.g. an existing third-party service, an auth model, a data store).

If there's no codebase (e.g. the user is in an empty directory), skip this and note in the BRD that current-state analysis wasn't possible.

### 3. Analyse

Before writing, think through:

- **Domain inventory first.** Go through the source and list every entity, relationship, role, lifecycle state, transition and business rule it mentions, **using its exact words**. This list is your working notes: from it you write the Domain Model (§7 of the template) compactly and once, and it is what you check the finished BRD against, so be exhaustive, including details buried in comments, footnotes or examples. When several candidates use the same entity, state or rule, merge them into one entry and note which capabilities use it. Where the source is ambiguous (two names for what might be the same thing, a state with no way in or out, rules that contradict each other), turn it into a clarification question for step 4. Don't resolve it yourself.

- **Business need vs. proposed solution.** Issues often prescribe a solution ("add a button that…"). Capture the underlying need as a Business Requirement and the prescribed behaviour as Functional Requirements, so the need survives if the solution changes.
- **Explicit vs. implicit requirements.** Explicit ones are stated. Implicit ones follow from context (e.g. a new form implies validation, error states, accessibility, spam protection). Include implicit ones, tag them `Inferred`, and record the assumption behind them in Assumptions. One assumption can cover several related requirements.
- **Actors and stakeholders.** Who uses it, who benefits, who maintains/approves it.
- **Gaps, ambiguities and conflicts.** Vague words ("fast", "simple", "secure"), missing edge cases, contradictions between issue body and comments, or conflicts with existing behaviour in the code. Each becomes a clarification question for step 4.
- **Scope boundaries.** Note what the source or its comments explicitly exclude; those go in Out of Scope. If you think something else should be excluded or deferred, that's a clarification question for step 4, not your decision.

### 4. Ask clarifying questions

Before writing, ask the user your questions in one batch, usually 3–8, most important first. For each, say briefly why it matters and give a suggested answer so they can reply quickly (e.g. "Q2: count unique visitors or total downloads? Suggest total downloads."). Use the AskUserQuestion tool for questions with clear options if it's available; otherwise ask in chat. Then **wait for the answers**.

- **Detail level:** if the user didn't give `detail:`, include it in the batch with a recommendation from the context: `brief` for a demo, internal or single-owner project or a small change; `standard` for most work; `full` for a contract, a regulated setting or a hand-off to an external team. Define the levels in one line each.
- Ask about anything whose answer would change the BRD's scope, requirements, priorities or acceptance criteria. Minor details that don't change the BRD can go straight to Open Questions.
- Write answers into the BRD tagged `Source (clarified by user)`.
- If the user tells you to proceed without answering, or some questions stay unanswered, use your suggested answer, record it in Assumptions, and keep the question in Open Questions.
- If you can't ask (e.g. you're running as a non-interactive subagent), handle every question that way and say so in your report.

### 5. Write the BRD

Read `references/brd-template.md` and `references/concise-writing.md` and follow them: structure, section order, IDs, priorities, origin marks, acceptance-criteria format, and the writing rules for the chosen detail level.

Write the Domain Model (§7) from your domain inventory before the requirements, then derive requirements from it. Every transition (`TR-`) and business rule (`RULE-`) must have a check, written in its own row (the *Check* column: one Given / When / Then line, or the `AC-` ID of a story's criterion that already checks it). Don't write an FR or a separate AC that only restates a rule or transition. Acceptance criteria under user stories cover the user-facing flow, normally one to four per story.

**Before saving, check the draft against the source and the "Do not do this" list:**
- Every entity, state, transition, role and rule in your inventory appears in the BRD, under the source's exact name. Search the draft for synonyms you might have slipped in.
- Out of Scope contains only explicit exclusions from the source or the user, and nothing unresolved.
- The BRD is at least as complex as the requirement: same number of entities, states and rules, each defined once.
- No requirement contains implementation detail that belongs in Appendix A; no behaviour is stated both as an FR and as an AC; no entity or rule is defined twice.
- **Size check:** run `python3 scripts/doc_stats.py <the BRD> --source <the source file>`. A BRD longer than a detailed source specification almost always has restated rules, design detail or repeated definitions; find and fix them, or explain the length in your report (for a short source, judge by the section sizes and duplicates instead).

Size the document to the requirement and the detail level. A one-line bug-ish request should yield a short BRD; a feature epic a longer one, but still shorter than its own source. Omit sections that don't apply and end with one `Omitted (not applicable): …` line, so reviewers know they were considered.

Mark the origin of requirements and assumptions (`S` / `I` / `C` / `U`) as the template's conventions describe.

Don't copy secrets (API keys, tokens, passwords, connection strings) or unnecessary personal data from the source or the code into the BRD. Refer to them generically, e.g. "the Web3Forms access key is hard-coded in `Contact.jsx`".

Never present invented specifics (numbers, SLAs, dates, names, budgets) as facts. If a target is needed but unknown, ask for it. If it's still unknown, record the proposed value in Assumptions and the question in Open Questions.

### 6. Save

- Default location: `docs/requirements/brd/BRD-<ref>-<short-kebab-slug>.md`, where `<ref>` is the issue number / ticket key (or the initiative slug when the source is a Discovery Brief, e.g. `BRD-brewhaus-rewards.md`) (e.g. `docs/requirements/brd/BRD-42-contact-form-spam-protection.md`, `docs/requirements/brd/BRD-PROJ-118-…`). With no reference, use today's date: `BRD-<YYYY-MM-DD>-<slug>.md`. Create the folder if it doesn't exist.
- Use an existing BRD folder/convention instead if the repo has one, or a path the user specified.
- **Separate BRDs on request only** (`separate`, or the user says candidates have different approvers or release dates): write the shared Domain Model, objectives and stakeholders once, in the first BRD, and have the others cite them by BRD and ID without redefining. Never repeat Document Control narrative, glossary or definitions.
- If the target file already exists, this is a revision: confirm with the user, then update **the same file**. Bump the version, add a change-log row and keep the existing IDs (see Phase hand-off). Git keeps the history, so don't create `-v2` copies.
- Don't commit unless asked.

### 7. Report back

In chat, keep it short: the file path, a two-to-three-sentence summary, counts (e.g. "4 BRs, 11 FRs, 5 NFRs"), the word count and its ratio to the source, any candidate left out and why, the **assumptions the user hasn't confirmed yet**, and the **top open questions** that most need a stakeholder's answer. Don't paste the whole document.
