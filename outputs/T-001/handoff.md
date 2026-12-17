# Handoff note: T-001

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation and the required call. Attacker access presumed ongoing. |
| Severity / owner | Critical / SOC Support |
| Last partner contact | 2026-12-09T16:04:00Z, by email (partner message from Ryan Castillo) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-09T17:04:00Z (ticket created_at plus 1 hour) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the technician and owner updates | SOC Support | now |
| Hold the outbound call with Ryan Castillo (he offered this morning) | SOC Support | now |
| Block sign-in, reset the password, revoke sessions, review MFA methods for `jordan.reyes@harborlane.example.com` | Bluegate IT Services | now |
| List and confirm every payment since 2026-12-08T13:03:52Z (7:03 a.m. Central, Tue) by phone | Harbor Lane finance, with Bluegate | now |
| Remove rule `..`, check mailbox forwarding settings | Bluegate IT Services | now, after sessions are revoked |
| Message trace for `jr.ap.archive@mailstore.example.com`; ask Jordan what else the caller asked for; warn staff | Bluegate IT Services | today |
| Re-check sign-ins and audit log for `203.0.113.45` | SOC Support | 2026-12-09T17:04:00Z |

## What the next shift should check first
1. `entra_signins` and `m365_audit` for `203.0.113.45` after 2026-12-09T08:37:58Z. Any sign-in or `MailItemsAccessed` after the partner says sessions were revoked means the revoke failed or the attacker has another way in: escalate to Tactical Response.
2. `m365_audit` for `Remove-InboxRule`, a new `New-InboxRule` on Jordan's mailbox, or `Set-Mailbox` forwarding changes. Also ask what Jordan said on the call: if the caller got remote access, treat it as endpoint compromise and re-route.

Our log data ends around 2026-12-09T15:53Z. Check whether newer data has arrived.

## Risks
- The attacker's session stayed valid for about 19 hours with no new MFA prompt. If revoking slips, they can keep reading mail and recreate the rule.
- Payment fraud: the rule forwards invoice and payment mail and hides it. The partner says two invoices were paid this week, and we can't link them to the attacker.
- The partner may not know about the 2026-12-09T08:15:33Z return visit, so make sure Ryan has it.
- Other staff may be called by the same caller.

## Suggestions offered to the partner
Raised only in the call brief as "worth considering", with no response yet: number matching and additional context, passkeys for staff who handle payments, two-person approval and phone checks for bank-detail changes, and telling key vendors.

## Not in the KB
None.
