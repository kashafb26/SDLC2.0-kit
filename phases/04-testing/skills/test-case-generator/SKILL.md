---
name: test-case-generator
description: Write detailed, traceable test cases (TC-) from BRD acceptance criteria, business rules, state transitions and NFRs plus backlog/task ACs and SDD error cases — positive, negative, boundary, state-transition and NFR cases with preconditions, synthetic test data, steps, specific expected results, priority, level and automation candidacy — with a coverage matrix and a CSV export for TestRail/Xray/Zephyr/Azure Test Plans. Crisp by default: each fact once, no padding. Run only when explicitly invoked with /test-case-generator.
disable-model-invocation: true
argument-hint: "<ref | BRD/SDD/plan paths> [scope: STORY-/FR-/AC- IDs, 'rules', 'lifecycle'] [csv]"
---

# Test Case Generator

Turn requirements into test cases a tester can run, or an engineer can automate, without guessing. Each case proves something specific that was asked for, at the agreed level, with concrete data and an expected result that is clearly pass or fail. Good test cases come from **systematic test design**, not intuition: every AC, rule, boundary and state transition is covered on purpose, and the coverage matrix proves it.

## Phase hand-off (SDLC 2.0 — 04 Testing)

- **Consumes:**
  - the BRD: `AC-`, `RULE-`, `TR-`, `NFR-` and `FR-` IDs, and the Domain Model names;
  - the SDD: `API-` contracts and error cases, `FLOW-`s and UI states;
  - the backlog: story and task ACs and E2E tasks;
  - the test plan, **if one exists** (optional, see below): risk areas and depth, levels, environments, test data and priorities;
  - the coding standards: E2E conventions such as selectors and test naming.
- **Produces:**
  - `docs/testing/TEST-CASES-<ref>-<slug>.md`, with `TC-NNN` IDs;
  - optionally, `docs/testing/TEST-CASES-<ref>-<slug>.csv` for import into a test management tool.
- **Next:**
  - automation implements the cases marked `Automate: Yes`, with test names that cite the `TC-` and `AC-` IDs (per `STD-TST`);
  - test runs record a result against each `TC-`;
  - defects cite the `TC-` and `AC-` they failed.
- **IDs are permanent once approved.** Revisions append IDs and mark dropped ones `Withdrawn`.

## Works with or without a test plan

This skill runs on its own. Many projects keep test cases without a formal test plan. If `docs/testing/TEST-PLAN-<ref>-*.md` exists, use its risk areas, levels, environments and `TD-` data sets. If it doesn't, **don't stop, and don't ask the user to create one.** Derive what you need yourself, and record the basis in Assumptions:

- **Risk depth:**
  - **High:** a `Must` requirement, or one involving money, data integrity, security, access control or state rules, or one that depends on a `Proposed` ADR or open question.
  - **Medium:** other `Must` and `Should` items.
  - **Low:** `Could` items.
- **Level:** the cheapest reliable level for each condition: unit or component tests for rules and validation, API tests for contracts and error cases, E2E for the story ACs, and manual checks for visual and exploratory work.
- **Test data:** define your own synthetic data sets in the document (with `TD-` IDs).
- **Environments:** put each case's environment needs (sandbox keys, seeded records, a controllable clock) in its Preconditions. List any you can't confirm as open questions.

## Ground rule: don't assume, ask

1. **Ask before assuming** the expected behaviour when the requirements are silent. For example: an exact error message, what happens at an exact boundary ("within 14 days": is day 14 inside?), or what an invalid state transition should do. Don't decide expected results yourself.
2. **Record every assumption** in **Assumptions** (`A-xx`). Mark each affected case `Expected: per A-xx`.
3. **Use Open Questions** (`Q-xx`). A case whose expected result depends on an open question is marked `Blocked (Q-xx)`.

## Test design techniques (use deliberately)

| Technique | Use for | Minimum |
|---|---|---|
| **AC-based** | Every acceptance criterion | ≥ 1 positive case per AC; a negative case where the AC implies a rejection |
| **Equivalence partitioning** | Inputs and fields | One case per valid partition and one per invalid partition (not every value) |
| **Boundary value analysis** | Limits: lengths, sizes, counts, money, time windows | Just below, on and just above each boundary |
| **Decision tables** | Business rules with combined conditions (`RULE-`) | One case per distinct rule outcome |
| **State transitions** | Lifecycles (`TR-`) | Every valid transition, plus at least one invalid transition per state where the BRD says it's disallowed |
| **Error guessing / SDD errors** | Every error case in the SDD interfaces | One case per error code or behaviour |
| **NFR checks** | Only NFRs in the BRD or SDD | Concrete, measurable checks (e.g. "status is announced by a screen reader") |

Use the risk depth, from the test plan or derived as above. High-risk areas get the full technique set; low-risk areas get positive and smoke cases.

## Do not do this

- **Don't invent expected results.** Expected behaviour comes from the AC, rule, SDD or spec. If they're silent, raise a question. Never write "an appropriate error is shown" when the wording is unspecified; write "error shown (wording per Q-xx)".
- **Don't write vague expected results.** "Works correctly", "as expected" and "no issues" are not results. State the observable outcome: what appears, what's stored, what's returned (status/code), what's not sent.
- **Don't go outside scope.** Only cover the requested scope and the in-scope requirements. Don't write cases for out-of-scope or `Won't` items.
- **Don't duplicate.** One case per distinct condition. Cover a partition once; don't repeat it with cosmetic variations.
- **Don't rename the domain.** Use the BRD names (`Booking`, `Provisional`, `Waitlist Entry`).
- **Don't use real personal data.** Use synthetic data only: `@example.com` or `.test` addresses, reserved phone numbers, and obviously fake names.
- **Don't write automation code here.** Mark automation candidates and note the level; the code comes later.
- **Don't restate requirements or repeat setup.** Cases cite the AC, rule or transition they check; shared preconditions and data are defined once and cited.

## Test case format

Use exactly this structure, so `scripts/to_csv.py` can export it:

```markdown
### TC-001: <short, specific title>
- **Traces:** AC-04.3, FR-12, STORY-07, TASK-07.1
- **Level:** E2E | API | Component | Unit | Manual
- **Type:** Positive | Negative | Boundary | State | Decision | NFR
- **Priority:** P1 | P2 | P3
- **Automate:** Yes | No (reason)
- **Status:** Ready | Blocked (Q-xx)
- **Preconditions:** …
- **Test data:** … (synthetic)

**Steps**
1. …
2. …

**Expected result**
- …
```

## Workflow

### 1. Read the inputs in full

Read the BRD, SDD, test plan, backlog and coding standards.

- **No test plan:** that's fine. Use the standalone rules in "Works with or without a test plan".
- **No BRD:** use the backlog and task ACs, or the SDD's `REQ-` baseline.
- **Scope:** respect the scope the user gives (stories, FRs, "rules", "lifecycle"). If none is given and the release is large, ask which scope to start with.
- **If you can't access an input, ask for it.**

### 2. Build the test-condition list

For the scope, list the **conditions** to cover, before writing any cases:

- each AC;
- each partition of each input;
- each boundary;
- each rule outcome;
- each valid transition and each relevant invalid transition;
- each SDD error case;
- each in-scope NFR check.

This list drives the coverage matrix.

### 3. Ask clarifying questions

Ask in one batch, including:

- unspecified expected results;
- inclusive or exclusive boundaries;
- invalid-transition behaviour;
- error wording;
- which data sets or accounts exist.

Give a recommendation for each. Then **wait for the answers**. If you can't ask, record assumptions and mark the affected cases `Blocked` or `per A-xx`.

### 4. Write the cases

Structure the document per `references/test-cases-template.md` and apply `references/concise-writing.md`: each fact once, no padding. Write each case in the format above, grouped by story, rule or lifecycle. Test cases are long by nature because coverage sets their number, so the saving is in the wording: shared preconditions and data are defined once (as `ENV-`/`TD-` entries) and cited, steps are short, and no case restates a requirement. Each case should:

- cover one condition;
- give concrete, synthetic data;
- have short numbered steps;
- have an observable expected result;
- set its priority from the risk depth and MoSCoW;
- set `Automate` (Yes for stable, repeatable, high-value checks; No for visual, exploratory or one-off checks, with the reason).

### 5. Build the coverage matrix and check

Map every condition and requirement ID to its cases. Check:

- **Coverage:** every AC in scope, every `RULE-` outcome and every `TR-` (valid ones, plus an invalid one where relevant) has at least one case.
- **Boundaries:** each boundary has its below, on and above cases.
- **Expected results:** none are vague; every one traces to a source or an assumption.
- **Duplicates:** none, and no precondition or data set is written out twice.
- **Data:** all test data is synthetic.
- **Concise:** run `python3 scripts/doc_stats.py <the document>` and look at repeated definitions and the section sizes.

### 6. Save, and export the CSV

- **Location:** default `docs/testing/TEST-CASES-<ref>-<short-kebab-slug>.md`. Create the folder if needed. If it already exists, update it: confirm with the user, keep the IDs, bump the version.
- **CSV:** if the user asked for it, or uses a test management tool, run `python3 <skill-dir>/scripts/to_csv.py <cases.md> <cases.csv>`. Use `--format testrail` or `--format xray` for those tools' column names, if asked.
- **Commits:** don't commit unless asked.

### 7. Report back

The path(s), the number of cases by level, type and priority, the coverage summary (ACs, rules and transitions covered, plus any gaps), the blocked cases and their questions, the automation candidates count, and the top open questions. Include the document's word count.
