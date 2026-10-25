---
name: design-doc-generator
description: Turn a BRD (or, if none exists, an issue, ticket, file or requirement text) into a Solution Design Document (SDD) covering high-level architecture and low-level design, grounded in the current codebase and traceable to the BRD's requirement IDs. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /design-doc-generator.
disable-model-invocation: true
argument-hint: "[BRD path or ref (e.g. BRD-42) | issue URL/#number | ticket key | file path | requirement text] [detail: brief | standard | full]"
---

# Design Doc Generator

Turn approved requirements into a Solution Design Document (SDD): how the system will meet them, at the level of detail a developer can build from and a reviewer can challenge. It covers the high-level design (architecture, components, key decisions) and the low-level design (data model, states, rules, interfaces, flows) in one Markdown document.

## Phase hand-off (SDLC 2.0 — 02 Design)

- **Consumes:** a BRD from `docs/requirements/brd/` (produced by `brd-generator`) with its IDs: `BR-`, `FR-`, `NFR-`, `US-`/`AC-`, `TR-`, `RULE-`, and its Domain Model. The BRD's *Design inputs from source* appendix lists implementation detail the original source stated (technologies, APIs, environment variables, deployment); treat each as an input to decide, not a requirement, and record the outcome as an ADR or a design element. Raw requirements are accepted when no BRD exists (see step 1), at the cost of weaker traceability. For an existing system, a codebase map (`docs/discovery/CODEMAP-<repo>.md`, from `codebase-map-generator`) is the starting point for **Current Architecture** and **Impact on Existing System**: cite its `CMP-`/`DS-`/`INT-` IDs and `HOT-` risks, and read the code only to go deeper where the change lands.
- **Produces:** `docs/design/SDD-<ref>-<slug>.md` with stable design IDs: `COMP-` components, `ADR-` decisions, `API-` interfaces, `FLOW-` key flows. Its traceability matrix maps every BRD ID to the design elements that satisfy it.
- **Next phases:** Development (03) builds from the components, data model and interfaces, keeping the BRD's entity names. Testing (04) uses the interfaces and flows, plus the BRD's AC/TR/RULE IDs, to write test cases.
- As with the BRD, **IDs are permanent once the SDD is approved** (Approvals table). Revisions append new IDs and mark dropped ones `Withdrawn`. A changed decision gets a new ADR that supersedes the old one; don't edit the old ADR's decision.

## Ground rule: don't assume, ask

A design document turns guesses into code. An assumed constraint or silently chosen technology becomes architecture that's expensive to undo. So:

1. **Ask before assuming.** When a requirement, constraint or design choice with real trade-offs is unclear, ask the user (step 4) instead of deciding alone.
2. **Record every assumption** in the **Assumptions** section (`A-xx`) with its impact if wrong. This covers proceeding without an answer, being unable to ask, or a decision you had to make.
3. **Use Open Questions** (`Q-xx`) for anything still needing input, linked to the assumption used in the meantime.

## Do not do this

- **Don't rename the domain.** Use the BRD's Domain Model names (entities, states, roles) exactly, in the data model, APIs, components and flows. If the BRD says *Booking*, the table/type/endpoint is *Booking*, not *Reservation*. Technical naming conventions (casing, plurals such as `bookings`) are fine. Synonyms are not.
- **Don't drop or weaken requirements.** Every `Must` FR, every NFR, and every `TR-` and `RULE-` must map to a concrete design element in the traceability matrix. If you can't design for one, list it as a gap and ask. Don't omit it.
- **Don't flatten lifecycles and rules.** Each BRD state and transition must be represented, e.g. as a state field plus the place each transition is enforced. Each business rule needs a named enforcement point (which component or layer, and how). "Validated in the backend" is not enough.
- **Don't change the requirements.** If the design reveals that a requirement is infeasible, conflicting or too costly, raise it as an Open Question or a BRD change request. Don't quietly design something different.
- **Don't design beyond scope.** No features, entities or integrations the BRD doesn't call for, and nothing from its Out of Scope.
- **Don't introduce technology silently.** A new framework, service, data store, paid product or infrastructure pattern not already in the codebase or required by the BRD needs an ADR with alternatives, and a question to the user if it's a real trade-off. Prefer the project's existing stack and patterns. Size the architecture to the problem; a portfolio site doesn't need microservices.
- **Don't put unresolved items under Non-goals or Out of Scope.** Only what the BRD or the user excluded goes there. Undecided items go in Open Questions.
- **Don't restate the BRD.** Cite its IDs and Domain Model names; the design adds only what the BRD doesn't say. Keep the traceability matrix as the one place requirements are mapped to design elements.

## Workflow

### 1. Get the requirements

**Read the input in full before designing anything:** the whole BRD, including Domain Model, Assumptions and Open Questions; or the whole issue, ticket, file or text including comments.

- **BRD path or ref** (`BRD-42`, `docs/requirements/brd/BRD-42-….md`): read it. If you're given only a ref, look in `docs/requirements/brd/`.
- **BRD status:** if the BRD is not approved (no Approvals entry), or has open questions that affect the design, tell the user and ask whether to proceed. If they say yes, record "Designed against draft BRD vX" as an assumption.
- **No BRD:** check `docs/requirements/brd/` for one that matches. If none exists, tell the user that `/brd-generator` would give better traceability, and ask whether to proceed from the raw input. If proceeding, fetch the source as `brd-generator` does (GitHub issues via `gh issue view <n> --comments`, Jira/ADO via an MCP tool or a paste, files via `pandoc`/`pdftotext`). Extract a numbered **Requirements Baseline** (`REQ-01`…, tagged `Source`/`Inferred`) in the SDD for the design to trace to, and record "No BRD; requirements extracted from <source>" as an assumption. If you couldn't ask (or the user didn't answer), also add an Open Question recommending `/brd-generator` before the SDD is approved, and repeat that recommendation in your report (step 8). Otherwise it ends up only in your working notes and never reaches a reviewer.
- **If you can't access the source, ask for it.** Don't design from a partial read or a title.

### 2. Understand the current system

Design must fit what exists. Go deeper than a BRD would:

- `README*`, `CLAUDE.md`, `docs/` (especially existing designs and ADRs in `docs/design/`), and the manifest (stack, framework versions, key libraries).
- The architecture in practice: folder structure, routing, state management, data access, auth, external services, config and env handling, deployment target (look for `vercel.json`, `Dockerfile`, CI workflows, IaC).
- The specific code the requirements touch: read it, don't just grep for it.
- Conventions to follow (naming, error handling, component patterns, tests).

If there's no codebase, say so in Current Architecture. Technology choices then become ADRs with questions (step 4); don't silently pick a stack.

### 3. Analyse

- **Requirement inventory:** list every BRD ID you must satisfy (FR, NFR, TR, RULE, plus entities and states). This becomes the traceability matrix and the checklist for step 6.
- **Design drivers:** the NFRs and constraints that shape the architecture most (cost, performance, security, existing stack, hosting).
- **Decisions with real trade-offs:** for each, identify 2–3 viable options, their pros and cons against the drivers, and a recommendation. These become ADRs.
- **Gaps and conflicts:** requirements that are infeasible as stated, conflict with each other or with the current system, or leave design-relevant details open. These become clarification questions.

### 4. Ask clarifying questions

Before writing, ask the user in one batch, most important first. Include:
- Each decision with a real trade-off: the options, your recommendation and why. Use AskUserQuestion for these if available.
- Missing or conflicting requirements that change the design.

Then **wait for the answers**.

- Record answered decisions as ADRs with status `Accepted` (decided by the user).
- If questions go unanswered, or the user says to proceed, or you can't ask (e.g. non-interactive subagent): use your recommendation, set the ADR status to `Proposed`, record an assumption, and keep the question open.
- Minor details that don't change the design can go straight to Open Questions.

### 5. Write the SDD

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Read `references/sdd-template.md` and follow its structure and conventions.

- Write the high-level design first (components and key decisions), then the low-level design derived from the BRD's Domain Model and requirements.
- Use Mermaid for diagrams, sized to the problem. A small change may need one sequence diagram; a new subsystem needs context, component, ER, state and sequence diagrams.
- Be concrete where it matters for building and reviewing: field names and types, endpoint shapes, error cases, where each rule is enforced, which files change. Leave out low-value detail such as boilerplate and obvious getters.
- Size the document to the change. Sections that don't apply get one line saying so.
- Don't copy secrets (keys, tokens, passwords) from the code into the SDD. Refer to them by name, e.g. the `WEB3FORMS_ACCESS_KEY` env var.

### 6. Check before saving

- **Traceability:** every BRD (or `REQ-`) ID from your inventory appears in the traceability matrix with a design element, or is listed as a gap with an Open Question.
- **Names:** BRD entity, state and role names are used exactly. Search for synonyms.
- **Decisions:** every new technology or pattern has an ADR, and every ADR's status is right (`Accepted` only when the user decided it or it's an existing project convention).
- **Scope:** nothing is designed outside the requirements, and nothing unresolved is marked out of scope.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save

- Default location: `docs/design/SDD-<ref>-<short-kebab-slug>.md`, using the same `<ref>` as the BRD (e.g. `docs/design/SDD-42-contact-form-spam-protection.md`). With no BRD, use the issue/ticket ref, or `SDD-<YYYY-MM-DD>-<slug>.md`. Create the folder if it doesn't exist.
- Use an existing design-doc folder or convention instead if the repo has one, or a path the user specifies.
- If the file already exists, it's a revision: confirm with the user, then update the same file. Bump the version, add a change-log row and keep the existing IDs.
- Don't commit unless asked.

### 8. Report back

In chat, keep it short: the file path, a 2–3 sentence summary of the architecture, whether it was designed against an approved BRD, a draft BRD or no BRD (if none, recommend `/brd-generator`), the key decisions (ADRs and their status), any requirements not fully covered, the assumptions not yet confirmed, and the top open questions. Don't paste the document. Include the document's word count.
