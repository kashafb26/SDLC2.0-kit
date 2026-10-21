# my notes (Kashaf) — 21 Oct (times are UK time, BST)
- ~9am merged the v1.1.0 PR, Vercel deployed by itself
- 9:20 redeployed the Apps Script relay as per runbook, generated a NEW relay secret (runbook says rotate on deploy) and put it in Script Properties
- updated CONTACT_RELAY_SECRET in Vercel... I think I only did Preview?? the env var screen has the env tickboxes
- ticked CHK-07 "secret matches" in the runbook, honestly didn't test prod, preview smoke test passed so assumed fine
- quiet day, no enquiries, didn't think anything of it
- 5:50pm-ish realised I'd had zero emails all day, normally get 3-4. checked Vercel logs → lots of relay_failed
- 6:35pm fixed prod env var + redeployed, sent myself a test enquiry, got the email + auto reply
- don't know how many real people tried. some might be bots.
