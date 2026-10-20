#### TASK-07.1: Submit button is disabled while sending (FE)
- **Type:** FE · **Parent:** STORY-07
- **Priority:** Should · **Wave:** W3 · **Size:** ≤ ½ day · **Status:** Ready
- **Traces to:** FR-12, AC-04.3, COMP-01, SDD §7.2, §7.6, WI-10 (part)
- **Depends on:** TASK-01.7 · **Blocks:** TASK-07.3
- **INVEST:** ✓

**Screen / component:** submit button (COMP-01).
**User-visible behaviour:** label "Sending…", reduced opacity, not clickable while sending; re-enabled on success or error. `submissionId` is reused on retry and renewed after success.
**States to cover:** sending, disabled.
**Accessibility:** `disabled` and `aria-busy` while sending.
**Responsive / theme:** both themes.
**Contract used:** API-01.

**Acceptance criteria**
- **AC-1** Given a submission in progress, when the visitor clicks submit again, then no second request is sent.
- **AC-2** Given the sending state, when inspected, then the button is `disabled`, has `aria-busy="true"` and reads "Sending…".
- **AC-3** Given an error, when the visitor retries, then the request carries the same `submissionId`; after a success, the next fill gets a new one.

