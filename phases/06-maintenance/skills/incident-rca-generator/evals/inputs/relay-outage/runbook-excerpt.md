# RUNBOOK-v1.1.0 (excerpt)
- CHK-07 Production `CONTACT_RELAY_SECRET` in Vercel matches the relay's Script Property (manual, owner) — ticked ✓ on 2026-10-21
- STEP-04 Deploy relay v14 to production (Apps Script) — rotate RELAY_SECRET in Script Properties; set the same value as CONTACT_RELAY_SECRET in Vercel (Production)
- SMK-01..03 Relay smoke checks — run against the TEST relay only (production relay calls not approved, Q-07)
- SMK-08 One real submission end to end in production — **not run** (marked "skip, quiet day")
- Rollback: Vercel instant rollback to previous deployment
