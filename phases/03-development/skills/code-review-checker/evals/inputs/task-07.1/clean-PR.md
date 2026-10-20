PR #32 (head: feat/TASK-07.1-disable-submit → base: main)
Title: feat(contact): disable submit and mark busy while sending (TASK-07.1)

Implements TASK-07.1 per SPEC-TASK-07.1 (approved).

- [x] AC-1 second click sends no request: `TASK-07.1 AC-1 …`
- [x] AC-2 disabled + aria-busy + "Sending…": `TASK-07.1 AC-2 …`
- [x] AC-3 submissionId reused on retry, renewed after success: `TASK-07.1 AC-3 …`

`npm run lint` passes. `npx vitest run app/components/Contact.test.jsx`: 3 passed.
