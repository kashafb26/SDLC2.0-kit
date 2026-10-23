# Concise Writing Rules

For every skill that writes a document. The goal is a document a busy reader can finish: **complete, but each fact stated once.** Cutting content is never the fix for length; saying it once, tersely, in the right document is.

## Detail levels

Skills that take a `detail` argument use these. If the user didn't give one, ask at intake and recommend one from the context (who reads it, how it will be used). Skills for short, single-purpose outputs (a spec or a code review for one issue) have no `detail` argument and apply the rules at `standard`.

| Level | Use when | What it means |
|---|---|---|
| `brief` | A demo, an internal or single-owner project, a small change, or a quick first pass | Core sections only; one line per item; short narrative; no risks below High; optional sections omitted |
| `standard` (default) | Most work | The skill's template with the rules below applied |
| `full` | A contract, a regulated or audited setting, or a hand-off to an external team | Every section, origin marks on every row, glossary, change log and approvals filled in. The rules on repetition and phase boundaries still apply |

## Rules

1. **Say it once.** Define each thing (entity, rule, term, decision, assumption) in one place. Everywhere else, cite its ID. Never restate a definition in a second section or document.
2. **Don't restate the Domain Model.** A requirement or acceptance criterion that only repeats a business rule or transition adds nothing: the rule's own row carries its check.
3. **One document per deliverable.** Don't split by candidate, audience or section unless the user asks. Separate documents duplicate their boilerplate and any shared definitions, and restart ID numbering, so the same ID means two things.
4. **Respect the phase boundary.** A requirements document says *what* and *why*. *How it's built* (APIs, protocols, libraries, env vars, file layouts, deployment steps) belongs in the design, and *how to run it* in the runbook. If the source states such detail, list it under "Design inputs from source" (one cited line each) for the next phase. Keep it in the requirement only when the source states it as a business constraint.
5. **Tables, not prose.** One line per item. No sentence that restates its heading, introduces the next section, or says what the section is for.
6. **Cap narrative sections.** Summary: 5 lines. Background and problem: 8 lines. If a discovery brief exists, link to it instead of retelling it.
7. **Omit what doesn't apply.** Don't write a heading to say "Not applicable". Drop the section, number the remaining sections consecutively (no gaps), and end the document with one line: `Omitted (not applicable): <section names>`.
8. **Marks only for exceptions.** Where a table has an origin or trace column, use short marks (`S` source, `I` inferred, `C` codebase, `U` clarified by user) with a pointer of at most four words. Put detail only where something isn't straight from the source.
9. **Minimal boilerplate.** Document control is 6 rows or fewer. The change log appears from the second version. Approvals list the named approvers, or one pending row.
10. **Glossary only for terms a reader wouldn't know.** Skip entities and terms already defined in the Domain Model.
11. **Risks that matter.** List risks that would change a decision. Not every conceivable risk.
12. **Short is not vague.** Trim words, never precision: keep IDs, full repo-relative file paths, exact names, numbers and units. "The contact form component" is shorter than `app/components/Contact.jsx` and worse.

## Size check before saving

Run `python3 scripts/doc_stats.py <your-document> --source <source-file>` (words per section, repeated definitions, size against the source) and look at the output:
- A requirements document **longer than a detailed source specification** almost always has restated rules, design detail or repeated definitions. Find them. When the source is only a short issue or a few paragraphs, expect the document to be larger, because IDs, tables and the domain model add structure; judge it by the section view and the duplicate report, not the ratio. If the length is justified, say why in your report.
- Any section over about 25% of the document needs a reason.
- Definitions found in more than one document should be removed from all but one.

Report the word count and the source ratio in your closing summary.
