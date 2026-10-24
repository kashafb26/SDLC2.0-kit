---
name: sow-generator
description: Write a scoping document or Statement of Work (SoW) for an agency/consultancy → client engagement — objectives, scope in/out, explicit assumptions, deliverables with acceptance criteria, milestones, roles, client responsibilities and dependencies, governance, change control, risks and sign-off — traced to the Discovery Brief, BRD, SDD and estimate. Scoping mode gives ranges and options early; SoW mode is the firm, contract-ready revision. No pricing (commercials referenced, not written), no invented dates or SLAs, no legal clauses. Optional .docx export. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /sow-generator.
disable-model-invocation: true
argument-hint: "<ref or input paths (DISC/BRD/SDD/EST/RFP/notes)> [scoping | sow] [docx] [detail: brief | standard | full]"
---

# SoW Generator

Write down **what will be delivered, what it depends on, how we'll know it's done, and how changes are handled**, for an engagement between a delivery team (agency or consultancy) and its client. SoWs rarely fail on what they say; they fail on what they leave unsaid:
- an assumption nobody wrote down;
- a client dependency nobody owned;
- a deliverable with no definition of done;
- an "obvious" exclusion that wasn't excluded.

This skill makes those explicit, and refuses to fill gaps with plausible-sounding numbers.

## Phase hand-off (SDLC 2.0 — 00 Discovery, scoping step)

- **Consumes:**
  - **Discovery Brief:** goals (`GOAL-`), metrics (`MET-`), constraints (`CON-`), requirement candidates (`CAND-`), stakeholders.
  - **BRD (when it exists):** `BR-`, `FR-` and `AC-` IDs, and the scope in and out.
  - **SDD (when it exists):** `COMP-` IDs, and its environments and integrations.
  - **Estimate (when it exists):** `WI-` items, points, forecast and risks.
  - **Backlog (when it exists):** waves.
  - **For a new engagement:** raw inputs such as an RFP, client brief, meeting notes or emails.
- **Produces:** `docs/scoping/SOW-<ref>-<slug>.md`. Optionally a `.docx` for the client. Stable IDs:
  - `DLV-` deliverables
  - `MS-` milestones
  - `CR-` client responsibilities
  - `CHG-` approved scope changes (assessed with `/change-request-generator`, which keeps the change log)
  - `A-`, `R-`, `Q-` for assumptions, risks and open questions
- **Modes:**
  - **Scoping**: early. Effort and timeline are ranges (or TBD), there may be scope options (e.g. MVP / Full), and there are many open questions.
  - **SoW**: firm. Scope, deliverables and milestones are tied to the BRD, SDD and estimate. It's a revision of the same document, keeping the IDs.
- **Next:**
  - **After a scoping doc:** run `/brd-generator` and `/estimate-generator`, then a SoW revision.
  - **After a SoW:** delivery runs through the backlog. Scope changes go through the SoW's change-control process and are re-scoped as SoW revisions.
- **IDs are permanent once the document is approved.** Revisions append IDs. Removed scope is marked `Withdrawn (change CHG-xx)`, not deleted.

## Ground rule: don't assume, ask

1. **Ask before assuming:**
   - the client's name and the engagement name;
   - who signs off;
   - start date and deadlines;
   - the team and roles;
   - what the client provides;
   - acceptance and sign-off windows;
   - working arrangements;
   - which scope option they want.
2. **Record every assumption** in **Assumptions** (`A-xx`), with its impact if wrong. In an SoW, assumptions are commitments. Phrase them so both sides can check them.
3. **Use Open Questions** (`Q-xx`), and say who should answer each (client or delivery side).

## Do not do this

- **Don't write prices, rates, fees or payment terms.** The commercial section only references the separate commercial proposal or agreement. Budget constraints from the inputs can be stated as constraints, attributed to their source.
- **Don't invent commitments.** No dates, effort figures, team sizes, SLAs, response times, warranty periods, uptime figures or support hours unless the user or an input gives them. Unknowns are `TBD (Q-xx)`. In scoping mode, ranges must come from the estimate or be clearly labelled as indicative, with their basis.
- **Don't write legal clauses.** Liability, indemnity, IP ownership, confidentiality, governing law, termination and the like belong in the master services agreement (MSA) or contract. Reference it ("Governed by the MSA dated <TBD>") and flag legal review. Don't draft them.
- **Don't let deliverables be vague.** Each `DLV-` states what is handed over, in what form, and its acceptance criteria (how the client verifies it). Point to BRD ACs or test exit criteria where they exist. "Website", with no definition of done, is not a deliverable.
- **Don't hide scope decisions.** Out of Scope lists only what was explicitly excluded (by the inputs or the user). Undecided items go to Open Questions. Never quietly drop them, and never quietly include them.
- **Don't change upstream documents.** If the SoW reveals gaps or conflicts in the BRD, SDD or estimate, raise them as questions.
- **Don't copy secrets or unnecessary personal data.** Refer to people by role and name only where they're signatories or owners.
- **Don't restate upstream documents.** Deliverables and scope cite the BRD, SDD and estimate IDs they come from; don't copy their text into the SoW.

## Workflow

### 1. Gather and read all inputs

Read every input in full: the Discovery Brief, BRD, SDD, estimate, backlog, RFP, notes and emails. If you're given a ref, look in the standard `docs/` folders. **If you can't access an input, ask for it.**

### 2. Choose the mode

- **SoW mode** needs an approved, or explicitly accepted, BRD and an estimate. Draft documents (v0.x, an empty Approvals table, `Proposed` ADRs that change scope) don't count. A SoW is a commitment, and committing to unapproved scope is how disputes start.
- **Scoping mode** is for everything earlier.

If the user asks for SoW mode before those inputs are approved:
1. Write the document in **Scoping mode**, using the full SoW structure and traces.
2. Say at the top which inputs still need approval.
3. Offer to reissue it as a SoW (same file, same IDs) once they're approved or the user explicitly accepts them as they stand.

Write a SoW on draft inputs only if the user explicitly insists after being told this. In that case, flag each draft input in Document Control and Assumptions.

### 3. Draft the content

- **Objectives:** from discovery goals and BRD business requirements, tied to metrics where known.
- **Scope:**
  - **In scope:** what will be delivered, traced to `CAND-`, `BR-`, `FR-` or `COMP-` IDs.
  - **Out of scope:** only explicit exclusions, with their source.
  - **Scoping mode:** may offer options (e.g. *Option A: MVP — CAND-01, CAND-02; Option B: Full*), with what each includes.
- **Deliverables (`DLV-`):** each has a description, format, the traces it delivers, its acceptance criteria, and its acceptance owner.
- **Milestones (`MS-`):** from the estimate's forecast and the backlog's waves, with the deliverables due at each. Dates only from inputs; otherwise relative ("MS-02: end of W3"), or TBD.
- **Roles:**
  - **Delivery side:** the roles, and names if given.
  - **Client side:** the decision-makers and approvers.
- **Client responsibilities (`CR-`):**
  - access, accounts and keys;
  - content and data;
  - decisions, and how quickly they're made;
  - environments;
  - third-party contracts;
  - stakeholder availability.

  Each one states the effect on the timeline if it's late.
- **Assumptions:** technical, organisational and scope. Pull them from the upstream documents' assumptions too.
- **Governance:** status cadence, the steering and escalation path, decision log, and reporting. Ask if it's unknown.
- **Change control:**
  1. **Request:** how a change is requested.
  2. **Assessment:** impact assessment (effort, timeline, risk).
  3. **Approval:** who approves.
  4. **Recording:** how the change is recorded (a new SoW version and change-log row).
- **Acceptance process:** how deliverables are submitted, reviewed and accepted, the review window (from inputs or TBD), and what happens to rejections.
- **Risks:** from the estimate, discovery and BRD, plus engagement risks (e.g. dependency delays).
- **Commercials:** a reference line only.

### 4. Ask clarifying questions

Ask in one batch:
- the client and signatories;
- dates;
- the team;
- the scope option;
- the client responsibilities and their turnaround times;
- acceptance windows;
- governance;
- the MSA reference.

Then **wait for the answers**. If you can't ask, keep TBDs, record assumptions, and list the questions.

### 5. Write the document

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/sow-template.md`, using the sections for the chosen mode.

### 6. Check before saving

- **Deliverables:** every `DLV-` has acceptance criteria and traces.
- **Milestones:** every `MS-` is tied to deliverables.
- **Client responsibilities:** every `CR-` has a timeline impact.
- **No invention:** no invented prices, dates, effort, SLAs or warranties. Every number comes from an input or the user.
- **No legal clauses:** only a reference to the MSA or contract.
- **Out of scope:** only explicit exclusions. Undecided items are in Open Questions.
- **Mode:** the mode is stated, and scoping ranges show their basis.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save, and optionally export

- **Save:** default `docs/scoping/SOW-<ref>-<slug>.md`. Create the folder if needed. A SoW revision of an existing scoping doc updates the same file:
  - bump the version;
  - change the mode;
  - add a change-log row;
  - keep the IDs.
- **`.docx` (on request):** convert with the docx skill if it's available, or with `pandoc SOW-….md -o SOW-….docx`. Tell the user the Markdown file remains the source.
- **Commits:** don't commit unless asked.

### 8. Report back

- the path or paths
- the mode
- a 2–3 sentence summary of the engagement
- the deliverables and milestones (count, plus the key ones)
- the client responsibilities that drive the timeline
- the top assumptions
- items left TBD
- the open questions, with who answers each
- reminders: legal review via the MSA, and pricing in the separate commercial proposal
- for scoping mode, the next step: BRD and estimate, then a SoW revision
- the document's word count
