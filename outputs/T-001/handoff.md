# Handoff note: T-001

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation. Call required and not yet made. |
| Severity / owner | Critical / SOC Support |
| Last partner contact | 2026-12-09T16:04:00Z, by email (Ryan Castillo, Bluegate IT Services) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff. Nothing has been sent. |
| Next check | 2026-12-09T17:04:00Z (ticket created_at plus 1 hour) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the technician and owner updates | SOC Support | now |
| Call Ryan Castillo (he offered "this morning") | SOC Support | now |
| Block sign-in, reset the password and revoke sessions for `jordan.reyes@harborlane.example.com` | Bluegate | now |
| Phone vendors to verify the two paid invoices on known numbers (finance, Priya's team) | Harbor Lane via Bluegate | now |
| Remove inbox rule `..` after sessions are revoked | Bluegate | now |
| Check mailbox forwarding settings, run a message trace for `jr.ap.archive@mailstore.example.com`, check the `RSS Feeds` folder | Bluegate | today |
| Review Jordan's MFA methods before unblocking | Bluegate | today |
| Warn staff about fake help-desk calls and ask Jordan what else the caller asked for | Bluegate | today |
| Check other mailboxes, especially finance, for the same rule | Bluegate | today |
| Check sign-in logs for further activity from `203.0.113.45` | SOC Support | by 2026-12-09T17:04:00Z |
| Payment-change hold and two approvers, phishing-resistant MFA for finance | Harbor Lane via Bluegate | this week |

## What the next shift should check first
1. Query `entra_signins` and `m365_audit` for `203.0.113.45` after 2026-12-09T08:37:58Z. Any success after Bluegate says it revoked sessions means the lockdown failed and the route needs rethinking.
2. Ask Ryan whether the two invoices have been confirmed with the vendors, and whether Jordan said the caller asked for anything else (software, remote access).

## Risks
- The attacker may still hold a valid session. They came back at 2026-12-09T08:15:33Z without a new MFA prompt. If the rule is removed before sessions are revoked, they can recreate it.
- Payment fraud: the rule targets invoice, payment, remittance, wire, ACH and bank-detail mail, and the partner says two invoices were paid this week. Bank-detail changes in the next few weeks are a likely fraud route.
- The report sat unread at the MSP for about a day (partner-reported), so remediation had not happened by the time of the return visit. Keep the tone free of blame.
- Scope gaps: only `HLA-WS-04` was checked in detail on the endpoint side, and I can't tell whether the audit source records MFA-method registrations.
- The system date when I worked this was 2026-12-17, but the ticket's own timeline (created 2026-12-09T16:04:00Z) is used for next-check timing. If the partner has not acknowledged it, the Critical call requirement stands.

## Not in the KB
None. Every step used comes from `revoke-sessions-and-reset-password.md`, `remove-malicious-inbox-rule.md`, `prevent-payment-fraud-after-bec.md`, `review-mfa-methods.md` or `recognize-fake-help-desk-calls.md`. The route-change conditions and the SOC's own log re-check are matrix and workflow judgments, not KB steps.
