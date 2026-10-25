---
name: test-plan-generator
description: Write a release-level test plan from the BRD, SDD, estimate, backlog and coding standards — scope, risk-based strategy, test levels (unit/component/API/E2E and the NFR types the requirements call for), environments and test data, entry/exit criteria per wave and for release, defect management, schedule and roles — traced to every AC and NFR. Crisp by default: each fact once, no padding, detail level brief, standard (default) or full. Run only when explicitly invoked with /test-plan-generator.
disable-model-invocation: true
argument-hint: "<ref (e.g. 42) | BRD/SDD/BACKLOG paths> [detail: brief | standard | full]"
---

# Test Plan Generator

Decide **how we'll prove the release meets its requirements**: what gets tested, at which level, how deeply (based on risk), where, with what data, and what "good enough to ship" means. The plan is the contract between development, QA and the business. The detailed test cases come next, with `test-case-generator`.

## Phase hand-off (SDLC 2.0 — 04 Testing)

- **Consumes:**
  - the BRD: `FR-`, `NFR-`, `AC-`, `RULE-` and `TR-` IDs, MoSCoW priorities, risks and constraints;
  - the SDD: `COMP-`, `API-` and `FLOW-` IDs, integrations, cross-cutting concerns and the deployment and environments section;
  - the estimate: risks and confidence;
  - the backlog: waves, wave exit criteria, E2E tasks and the Definition of Done;
  - the coding standards: `STD-TST-*` testing rules, tooling and CI.
- **Produces:** `docs/testing/TEST-PLAN-<ref>-<slug>.md`. Plan IDs:
  - `RA-` risk areas;
  - `ENV-` environments;
  - `TD-` test data sets;
  - `EC-` entry criteria;
  - `XC-` exit criteria.
- **Next:** `test-case-generator` can write `TC-` cases following this plan's levels, priorities and data. The test results are judged against this plan's exit criteria for the release go/no-go.
- **Standalone:** the plan doesn't need test cases to exist, and `test-case-generator` doesn't need this plan. Use either or both. For example, a team that keeps its cases in a test management tool may want only the plan, and a small project may want only test cases.
- **IDs are permanent once the plan is approved.** Revisions append IDs and mark dropped ones `Withdrawn`.

## Ground rule: don't assume, ask

1. **Ask before assuming** anything that shapes the plan:
   - which environments exist (staging, preview, test accounts, sandbox keys);
   - who tests;
   - what tooling is allowed;
   - NFR targets the BRD doesn't quantify;
   - the release date;
   - what counts as an acceptable known-defect level.
2. **Record every assumption** in **Assumptions** (`A-xx`).
3. **Use Open Questions** (`Q-xx`). An unresolved environment or tool question is a test risk too.

## Do not do this

- **Don't drop requirements.** Every BRD `AC-` and every testable `NFR-` maps to a test level in the traceability summary, as do the `RULE-` and `TR-` items for complex domains. If something can't be tested, say why and how it will be verified instead (review, monitoring, manual sign-off).
- **Don't test what's out of scope.** Only what the BRD, SDD or user excluded goes in Out of Scope. Undecided items go in Open Questions.
- **Don't invent NFR targets.** If the BRD says "fast" with no number, the performance target is `TBD (Q-xx)`, not a made-up 200 ms. Plan NFR testing only where the BRD or SDD has an NFR; propose the rest as questions.
- **Don't assume environments, keys or tools exist.** Each environment, third-party sandbox or test key, and test tool needs a source (SDD, standards, codebase) or a question. Proposing a new tool (e.g. a load-testing tool) needs a question and must follow the standards' dependency rules.
- **Don't use real personal data in test data.** Use synthetic data only, such as `@example.com` addresses and reserved phone ranges. Name the masking approach if production-like data is unavoidable.
- **Don't write test cases here.** The plan sets the strategy and criteria. Detailed steps belong in `test-case-generator`.
- **Don't restate requirements.** Scope, risks and criteria cite story, `FR-`, `NFR-` and `RULE-` IDs; the plan says how they're tested, not what they say.

## Workflow

### 1. Read the inputs in full

Read the BRD, SDD, estimate, backlog and coding standards, plus the Discovery Brief if it exists. If you're given only a ref, look in the standard `docs/` folders.

- **Missing inputs:**
  - **No backlog:** plan at the BRD and SDD level. Waves and schedule are then `TBD`.
  - **No standards:** note that the tooling is unknown and ask.
  - **No BRD:** use the SDD's `REQ-` baseline.
- **Drafts:** if inputs are drafts or have open questions affecting what will be tested, say so and ask whether to proceed.
- **The codebase:** check for existing test tooling, CI and test folders. Don't assume any of it exists.
- **If you can't access an input, ask for it.**

### 2. Analyse

- **Scope:** the features (stories/FRs) and NFRs in scope for this release, by priority.
- **Risk areas (`RA-`):** group the requirements into areas and rate each area's likelihood of failure (complexity, new technology, integrations, `Proposed` ADRs, low-confidence estimates) and its impact (Must priority, money, data, security, safety, reputation). Risk sets the **test depth**:
  - High: all levels, plus negative and boundary cases, plus automation.
  - Medium: the main paths and key negatives.
  - Low: smoke testing.
- **Levels and types:** for each area, choose the levels that give the cheapest reliable evidence:
  - unit or component tests for rules and validation;
  - API or integration tests for contracts and errors;
  - E2E tests for the user journeys and the story ACs;
  - NFR types only where required (accessibility, security, performance, compatibility, reliability, privacy).
- **Environments and data:** what each level needs, including third-party sandboxes and test keys, seeded data and mocks.
- **Criteria:**
  - **Entry criteria for testing to start:** e.g. the build deploys, the environment and keys are ready, the spec is approved.
  - **Exit criteria per wave:** reuse the backlog's wave exit criteria.
  - **Release exit criteria:** e.g. all Must ACs pass, no open Blocker or Major defects, NFR checks pass, and known defects are accepted by the owner.

### 3. Ask clarifying questions

Ask in one batch: environments and keys, tools, NFR targets, the release date, who tests, and the acceptable known-defect policy. Give a recommendation for each, and use AskUserQuestion if it's available. Then **wait for the answers**. If you can't ask, record assumptions and keep the questions open.

### 4. Write the plan

Apply `references/concise-writing.md` throughout: each fact once, tables over prose, no padding; the `detail` level sets how much goes in. If the user didn't give one and you can ask, recommend a level from the context (brief for a demo or small change, standard for most work, full for a contract or hand-off); if you can't ask, use standard and say so.

Follow `references/test-plan-template.md`. Keep it decision-focused: a reader should see quickly what's tested how, and when the release is good enough.

### 5. Check before saving

- **Traceability:** every BRD AC and testable NFR (and every RULE/TR, if present) maps to a level and a risk area.
- **NFR targets:** each is from the BRD or SDD, or marked `TBD (Q-xx)`.
- **Sources:** every environment, key and tool has a source or a question.
- **Exit criteria:** they're measurable (counts, severities, named checks), not "quality is good".
- **Data:** test data is synthetic.
- **Concise:** each fact is stated once, sections that don't apply are omitted, narrative is within its caps. Run `python3 scripts/doc_stats.py <the document>` and look at the section sizes and repeated definitions.

### 6. Save

- **Location:** default `docs/testing/TEST-PLAN-<ref>-<short-kebab-slug>.md`. Create the folder if needed.
- **Revisions:** if the plan already exists, this is a revision. Confirm with the user, bump the version and keep the IDs.
- **Commits:** don't commit unless asked.

### 7. Report back

The path; the scope (features and NFRs); the risk areas, with their depth; the levels and tools (noting which are proposed); the environment and data prerequisites that are still open; the release exit criteria; assumptions not yet confirmed; the top open questions. Suggest `/test-case-generator` as the next step. Include the document's word count.
