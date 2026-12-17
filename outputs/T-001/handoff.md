# Handoff note: T-001

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation; outbound call required and not yet made |
| Severity / owner | Critical / SOC Support |
| Last partner contact | 2026-12-09T16:04:00Z, partner email (ticket created_at) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-09T17:04:00Z (created_at plus 1 hour). The environment date is 2026-12-17, so this time may already have passed; check whether anything was sent. |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the technician and owner updates | SOC Support analyst | now |
| Call Ryan Castillo (Bluegate) using the call brief | SOC Support analyst | now |
| Block sign-in, reset password, revoke sessions for `jordan.reyes@harborlane.example.com`, then remove rule `..` | Bluegate | now |
| List and phone-confirm every payment since 2026-12-08T13:03:52Z; call the bank about any unrecognised account | Harbor Lane finance, with Bluegate | now |
| Review MFA methods, forwarding settings, message trace, RSS Feeds folder, other mailboxes | Bluegate | today |
| Staff warning about fake help-desk calls | Bluegate / Harbor Lane | today |
| Re-check sign-ins and audit log for `203.0.113.45` after remediation | SOC Support | 2026-12-09T17:04:00Z, then daily |

## What the next shift should check first
1. `entra_signins` and `m365_audit` for any sign-in or activity from `203.0.113.45` after 2026-12-09T08:37:58Z. A new sign-in after Bluegate revokes sessions means the fix failed, and Tactical Response should be considered.
2. `m365_audit` for `Remove-InboxRule` on `jordan.reyes@harborlane.example.com`, and for any new `New-InboxRule` on any mailbox, which would show the rule is gone or the attacker is back.

## Risks
- The attacker's session was still valid on 2026-12-09 and may not have been ended; it could be used to recreate the rule, forward more mail or send fraudulent payment requests.
- The partner's shared inbox delayed pickup of the first report, so the exposure since 2026-12-08T13:03:52Z is longer than it should have been. The two invoices paid this week may have been affected.
- Mail already forwarded can't be recalled. The attacker may try lookalike-address fraud later.
- Other mailboxes (finance first) have not been checked by us for attacker activity beyond the logs we have.

## Not in the KB
None.
