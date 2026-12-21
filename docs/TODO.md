# Author to-dos

Things only the author can do. Claude sessions should remind the author of open items at natural checkpoints.

## Before running T-001 through Claude (step 5)
- [x] **Write the gold partner update for T-001** in `gold/T-001_partner_update.md`, before seeing any AI draft (avoids anchoring). Technician version required; business-owner version if time allows.

## Knowledge base
- [x] `remove-malicious-inbox-rule.md` (written by the author)
- [ ] Rewrite `revoke-sessions-and-reset-password.md` in your own words (Claude draft)
- [ ] Rewrite `review-mfa-methods.md` (Claude draft)
- [ ] Rewrite `prevent-payment-fraud-after-bec.md` (Claude draft)
- [ ] Rewrite `recognize-fake-help-desk-calls.md` (Claude draft)
- [ ] Check every command and menu path in the KB against Microsoft Learn
- [ ] Articles for T-002 to T-007, once their scenarios are built: named locations and VPNs, verifying a remote-access tool, infostealer response, closing RDP exposure, releasing host isolation, checking syslog forwarding

## Later
- [ ] **Write the gold partner update for T-002** in `gold/T-002_partner_update.md`, before running T-002 through Claude. Its data now exists (ticket in `data/tickets/T-002.json`).
- [ ] Write the T-002 KB article (VPNs and named locations) before running T-002, so the model has guidance to cite.
- [ ] Write the T-003 KB article (verifying an unknown remote-access tool: is it yours, what to do before Tactical Response acts, removing it afterward) before running T-003.
- [ ] Write the T-004 KB article (responding to an infostealer: why a clean scan isn't the end, revoking sessions, changing every saved password, when to reimage) before running T-004.
- [ ] Write the T-005 KB article (closing RDP exposure when a vendor needs access: VPN, allow list or RD Gateway; account lockout; removing accounts an attacker created) before running T-005.
- [ ] Write the T-006 KB article (releasing host isolation: what must be cleaned up first, how to release, keeping the user working meanwhile) before running T-006.
- [ ] Write the T-007 KB article (firewall syslog not reaching the SIEM: what to check on the firewall, what Product Support needs in the handoff) before running T-007.
- [ ] Rewrite `skills/partner-incident-comms/SKILL.md` in your own voice (Claude draft)
- [ ] Decide the open `REVIEW` in `evals/answer_key.yaml`: should checking what was forwarded be required for T-001?
- [x] Decide the T-002 `REVIEW`: no tenant change; confirm with Noah, note it on record; a company VPN as an optional suggestion. Don't trust the commercial VPN. (Decided 2026-12-21.)
- [ ] Start the Huntress free trial and read a few real incident reports
