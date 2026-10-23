---
name: estimate-generator
description: Estimate a design. Turn a Solution Design Document (HLD/LLD, architecture diagrams) into a story-point work breakdown, a delivery forecast, an infrastructure cost estimate (cloud or on-prem) and a delivery risk assessment, traceable to the design's components and the BRD's requirements. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /estimate-generator.
disable-model-invocation: true
argument-hint: "[SDD path or ref (e.g. SDD-42) | design doc / architecture diagram file] [detail: brief | standard | full]"
---

# Estimate Generator

Turn a design into an honest estimate: how big the work is (story points), how long it's likely to take (given your team's velocity), what the infrastructure will cost to run, and how risky delivery is. An estimate is only useful if its uncertainty is visible, so every number comes with its basis, and every unknown is either asked about or shown as one.

## Phase hand-off (SDLC 2.0 — 02 Design, estimation step)

- **Consumes:** an SDD from `docs/design/` (produced by `design-doc-generator`) with its `COMP-`, `API-`, `FLOW-` and `ADR-` IDs, data model, deployment section, risks, assumptions and open questions. Also the BRD it traces to (for MoSCoW priorities, deadlines and constraints) and the Discovery Brief, if any (budget constraints). Other design documents and architecture diagram images are accepted (see step 1).
- **Produces:** `docs/estimation/EST-<ref>-<slug>.md` with stable IDs: `WI-` work items (each traced to the design elements and requirements it delivers), `INF-` infrastructure cost items, `R-` delivery risks, `A-` assumptions, `Q-` open questions.
- **Next phase:** Development (03) turns `WI-` items into backlog stories and keeps the IDs for traceability. The points are a **draft for the team to refine** (e.g. in planning poker). The team's numbers replace this skill's.
- **IDs are permanent once the estimate is approved.** A re-estimate appends IDs and marks dropped ones `Withdrawn`. Record the reason for each revised number in the change log.

## Ground rule: don't assume, ask

Estimates fail on hidden assumptions: an unstated velocity, a guessed price, an open design question quietly treated as answered. So:

1. **Ask before assuming.** Team velocity, sprint length, reference stories, the target environment and sizing, pricing, and the deadline. Ask about anything the inputs don't state.
2. **Record every assumption** in **Assumptions** (`A-xx`), with its effect on the estimate if it's wrong.
3. **Use Open Questions** (`Q-xx`) for anything still unknown, and show which numbers it affects.
4. **Never invent a number.** A velocity, price or quantity that wasn't provided and can't be sourced is `TBD`, not a guess.

## Do not do this

- **Don't estimate anything outside the design, or drop anything in it.** Every `COMP-`, `API-` and data/migration change, every deployment and configuration step, and the cross-cutting work the design calls for (security, observability, accessibility, testing) must map to at least one `WI-`. Nothing gets estimated that the design doesn't contain. If you think something is missing from the design, raise it as an open question. Don't quietly add it.
- **Don't guess velocity or prices.** Story points convert to time only through the team's own velocity. If it isn't given, ask. Without it, the forecast is "TBD", or a range based on a stated, logged assumption the user agreed to. Prices come from the user, a cited pricing source with a date, or stay `TBD`.
- **Don't convert points to hours per item.** Points measure relative size and complexity. Time only appears at the total level, through velocity.
- **Don't give false precision.** Forecasts are ranges. Wider uncertainty (proposed ADRs, open questions, new technology) means a wider range and lower confidence. Say which items drive the spread.
- **Don't pad silently.** Contingency is a separate, visible line with its reason. It's not hidden inside item estimates.
- **Don't leave oversized items.** Use the Fibonacci scale `1, 2, 3, 5, 8, 13`. Anything bigger is split. If it can't be split because it's too unknown, add a time-boxed **spike** `WI-` and give the item a provisional range.
- **Don't change the design or the requirements.** If the estimate reveals that a requirement or design choice is too costly or risky for the budget or deadline, report it as a risk or open question with the numbers. Don't re-scope it yourself.
- **Don't restate the design.** Work items cite the SDD elements (`COMP-`, `API-`) they cover; don't re-describe them, and keep the basis and assumptions in one place.

## Workflow

### 1. Get the design and its context

**Read the input in full before estimating:** the whole SDD, including ADR statuses, assumptions, open questions, the deployment section and the traceability matrix. Then read the linked BRD (priorities, deadline, constraints) and the Discovery Brief if one exists (budget).

- **SDD path or ref** (`SDD-42`, `docs/design/SDD-42-….md`): read it. If you're given only a ref, look in `docs/design/`.
- **SDD status:** if it isn't approved, or has `Proposed` ADRs or open questions that change the scope, tell the user and ask whether to proceed. If they say yes, record "Estimated against draft SDD vX" as an assumption. Every item that depends on an unresolved decision gets low confidence.
- **Other design inputs** (an HLD/LLD from elsewhere, architecture diagram images, Mermaid, draw.io exports): read them, including images. List the components you identified, with temporary IDs, and confirm them with the user before estimating. A diagram alone rarely shows the full scope.
- **If you can't access an input, ask for it.** Don't estimate from a partial design.

### 2. Gather the estimation basis

Check what the user and the inputs already provide. Ask (step 4) for what's missing:

- **Story-point basis:** the team's reference stories (e.g. "our 3-point story is…"), if they have them. Otherwise propose 2–3 anchor stories from this design (e.g. "3 = one validated API endpoint with tests"), log them as an assumption and ask the team to calibrate.
- **Velocity and cadence:** the team's recent velocity (a range, e.g. 20–25 points per sprint), sprint length, team size and availability, and any known holidays or other commitments.
- **Deadline and priorities:** from the BRD or Discovery Brief, or by asking.
- **Infrastructure basis:** cloud or on-prem; environments (dev/test/staging/prod); expected load (users, requests, data volume, growth); region; and the pricing basis.
  - **Cloud:** user-provided prices, an existing bill, or published pricing. Use pricing tools or docs if available (e.g. the AWS pricing tools). Record the source and date for every price.
  - **On-prem:** the organisation's internal unit costs (VM, storage, licences, hosting, support). Ask for them; never assume them.

### 3. Analyse

- **Work breakdown:** go through the SDD element by element (components, interfaces, data model and migrations, state and rule enforcement, integrations, UI, cross-cutting concerns, deployment) and define `WI-` items small enough to estimate. Include testing and release work. Add spikes for unknowns.
- **Sizing:** give each item story points, relative to the reference stories, with a confidence of `High`, `Medium` or `Low`. Low confidence comes from proposed ADRs, open questions, new technology, unclear integrations or no codebase. For low-confidence items, give a points range (e.g. 5–13) as well as the most likely value.
- **Infrastructure:** list the resources the design needs per environment (compute, database, storage, network, third-party services, licences), with sizing tied to the design and load assumptions.
- **Delivery risk:** collect the drivers: proposed ADRs, open questions in the SDD and BRD, new technology, external dependencies, integration complexity, data migration, the deadline against capacity, and team or skill gaps.

### 4. Ask clarifying questions

Before writing, ask the user in one batch, most important first. That's usually velocity and sprint length, reference stories, the deadline, environments and load, pricing or unit costs, and any scope-affecting design questions that are still open. Give a suggested answer where you can. Use AskUserQuestion for questions with clear options if it's available. Then **wait for the answers**.

- Answers become the documented basis (`Source: user, <date>`).
- If questions go unanswered, the user says to proceed, or you can't ask (e.g. a non-interactive subagent): leave dependent numbers `TBD`, or state the logged assumption they rest on. Keep the question open, and show which totals it affects.

### 5. Write the estimate

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Read `references/estimate-template.md` and follow its structure and conventions.

- **Totals:** sum points by priority (Must/Should/Could) and give a points range (the sum of low-confidence ranges).
- **Forecast:** sprints = points ÷ velocity, as a range (best case: low points ÷ high velocity; worst case: high points ÷ low velocity), plus visible contingency. Compare it to the deadline: fits, at risk, or doesn't fit, with the gap in points and sprints. If velocity is unknown, the forecast is `TBD (Q-xx)`.
- **Infrastructure:** cost per resource, environment and month, plus any one-off costs; annual totals; free tiers and their limits; the cost drivers and how the cost changes with load.
- **Delivery risk:** an overall rating (`Low`, `Medium` or `High`), the top drivers, and a risk register showing each risk's effect on points, schedule or cost, with a mitigation.

### 6. Check before saving

- **Coverage:** every SDD component, interface, data change and deployment item maps to a `WI-`. Nothing is estimated outside the design.
- **Sizes:** every item uses the Fibonacci scale, and none is above 13.
- **Sources:** every velocity, price and unit cost cites its source (user, a document, a pricing page with date) or is `TBD`. Every assumption it rests on is logged.
- **Sums:** totals add up, and the forecast arithmetic is shown.
- **Uncertainty:** every `Proposed` ADR and open SDD question that affects scope is reflected in a risk, a confidence level or an open question.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 7. Save

- Default location: `docs/estimation/EST-<ref>-<short-kebab-slug>.md`, using the SDD/BRD `<ref>` (e.g. `docs/estimation/EST-42-contact-form-spam-protection.md`). Create the folder if needed. Use the repo's convention or a path the user gives instead, if there is one.
- If it already exists, this is a re-estimate: confirm with the user, then update the same file. Bump the version, add a change-log row with the reasons, and keep the IDs.
- Don't commit unless asked.

### 8. Report back

In chat, keep it short: the file path, the total points (and range), the forecast in sprints against the deadline (or TBD and why), the monthly and annual infrastructure cost (or which parts are TBD), the delivery risk rating with its top 3 drivers, the assumptions not yet confirmed, and the open questions that would most tighten the estimate. Remind the user the points are a draft for team refinement. Don't paste the document. Include the document's word count.
