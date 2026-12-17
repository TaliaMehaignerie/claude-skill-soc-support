# Handoff note: T-001

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation. A call is required and not yet held. |
| Severity / owner | Critical / SOC Support |
| Last partner contact | 2026-12-09T16:04:00Z, email from Ryan Castillo (Bluegate IT Services) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-09T17:04:00Z (ticket created_at plus 1 hour) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the technician and owner updates | SOC Support | now |
| Call Ryan Castillo; get agreement to block sign-in, reset password, revoke sessions | SOC Support | now (required, Critical) |
| Block sign-in, reset password, revoke sessions for jordan.reyes | Partner (Bluegate) | now |
| Review MFA methods and Entra audit for new registrations | Partner | now, before unblocking |
| Remove rule ".." and check mailbox forwarding | Partner | now, after sessions are revoked |
| List and phone-verify payments since 2026-12-08T13:03:52Z, including the two invoices | Partner / client finance | now |
| Message trace to jr.ap.archive@mailstore.example.com | Partner | today |
| Ask Jordan what else the caller asked for; warn staff; check other mailboxes | Partner | today |
| Re-check logs for 203.0.113.45 and for the rule after the partner confirms | SOC Support | 2026-12-09T17:04:00Z |

## What the next shift should check first
1. entra_signins and m365_audit for any activity from 203.0.113.45 after 2026-12-09T08:37:58Z, especially any success after the partner says sessions were revoked. A return means escalate to Tactical Response.
2. Whether the partner confirmed removal of rule ".." and what they found in Get-InboxRule, MFA methods and the message trace. Also whether Jordan reported anything new about the caller (partner-reported).

## Risks
- The attacker's session stayed valid for roughly 19 hours after the first sign-in and after the SOC report. If revocation slips, they can read more mail or recreate the rule.
- Vendor payment fraud: payment mail has been forwarded and hidden since 2026-12-08T13:11:26Z. The partner reports two invoices were paid this week. Recovery chances fall quickly.
- The attacker already knows vendor and invoice details, so lookalike-address fraud may follow in the coming weeks.
- Other staff may have been called by the same caller. Not yet known.
- The ticket timestamps are 9 December, but today's date in the desk system is 2026-12-17. Confirm the ticket is still current and that the 17:04Z check isn't already past.

## Not in the KB
None.
