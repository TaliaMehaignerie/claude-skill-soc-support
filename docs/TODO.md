# Author to-dos

Things only the author can do. Claude sessions should remind the author of open items at natural checkpoints.

## Before running T-001 through Claude (step 5)
- [x] **Write the gold partner update for T-001** in `gold/T-001_partner_update.md`, before seeing any AI draft (avoids anchoring). Technician version required; business-owner version if time allows.

## Knowledge base
Decided 2026-12-22: the KB is simulated context, so its wording needn't be the author's. But the model acts on it as instructions, so the author reviews each article for its decisions and its facts, then labels it honestly.
- [x] `remove-malicious-inbox-rule.md` (written by the author)
- [x] Claude: fact-check every command, menu path and Windows code in the KB against Microsoft Learn (done 2026-12-22: menu paths and labels corrected; the "a reset alone leaves the session working" claim softened to what Microsoft documents; the infostealer article no longer says revoke first)
- [ ] Decide whether to change step 1 of your T-004 gold update ("Revoke … first … The order is important"): Microsoft's docs don't support a required order
- [ ] Read each Claude-drafted article for the decisions it makes about the fictional SOC, and change any you disagree with. Start with the four that shaped drafts:
  - [ ] `review-mfa-methods.md` (the passkeys advice in T-001 came from it)
  - [ ] `respond-to-infostealer.md` (add the payment check, so it matches your T-004 gold update)
  - [ ] `release-host-isolation.md` (step 3 clarified 2026-12-22: the SOC removes persistence)
  - [ ] `verify-unknown-remote-access-tool.md`
  - [ ] the rest: `revoke-sessions-and-reset-password.md`, `prevent-payment-fraud-after-bec.md`, `recognize-fake-help-desk-calls.md`, `impossible-travel-and-vpns.md`, `syslog-source-stopped.md` (`close-exposed-rdp.md` is for T-005, out of scope: skip)
- [ ] Relabel each reviewed article: change "DRAFT by Claude" to "Drafted by Claude, reviewed by the author", and say so in the README's AI-use section

## Later
- [x] **Write the gold partner update for T-002** in `gold/T-002_partner_update.md`, before running T-002 through Claude. (Done 2026-12-22.)
- [x] **Write the gold partner update for T-003** in `gold/T-003_partner_update.md`, before running T-003 through Claude. (Done 2026-12-22.)
- [x] **Write the gold partner update for T-004** in `gold/T-004_partner_update.md`, before running T-004 through Claude. (Done 2026-12-22.)
- [x] **Write the gold partner update for T-006** in `gold/T-006_partner_update.md`, before running T-006 through Claude. (Done 2026-12-22.)
- [x] **Write the gold partner update for T-007** in `gold/T-007_partner_update.md`, before running T-007 through Claude. (Done 2026-12-22. T-005 dropped from scope.)
- [ ] Read `skills/partner-incident-comms/SKILL.md` closely and reword anything that doesn't sound like you, so you can explain every rule (higher priority than the KB: it's the main deliverable)
- [ ] Decide the open `REVIEW` in `evals/answer_key.yaml`: should checking what was forwarded be required for T-001?
- [x] Decide the T-002 `REVIEW`: no tenant change; confirm with Noah, note it on record; a company VPN as an optional suggestion. Don't trust the commercial VPN. (Decided 2026-12-21.)
- [ ] Start the Huntress free trial and read a few real incident reports
