# Handoff note: T-001

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation; call with Ryan Castillo (Bluegate) required |
| Severity / owner | Critical / SOC Support |
| Last partner contact | 2026-12-09T16:04:00Z, email from Ryan Castillo |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-09T17:04:00Z (ticket created_at plus 1 hour) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Send the technician and owner updates after review | SOC Support | now (partner update due within 1 hour of 2026-12-09T16:04:00Z) |
| Call Ryan Castillo | SOC Support | now (he offered this morning) |
| Block sign-in, reset password, revoke sessions for `jordan.reyes@harborlane.example.com` | Partner (Bluegate) | now |
| Payment check by phone for payments since 2026-12-08T13:03:52Z; bank if any is unfamiliar | Partner / Harbor Lane (Priya) | now |
| Remove rule `..` after revoking; check mailbox forwarding; message trace to `jr.ap.archive@mailstore.example.com` | Partner (Bluegate) | now / today |
| Review MFA methods; get call details from Jordan; warn staff; check other mailboxes for new rules | Partner (Bluegate) | today |
| Re-check the sign-in and audit logs for `203.0.113.45` after the partner says sessions are revoked | SOC Support | 2026-12-09T17:04:00Z, then after the partner confirms |

## What the next shift should check first
1. Entra sign-ins and m365_audit for `203.0.113.45` after 2026-12-09T08:37:58Z (the last attacker event). A sign-in after the partner says it revoked sessions means the revoke failed or a method was added; send this to Tactical Response.
2. `Get-InboxRule` output, and whether the partner says rule `..` is gone. Also any new `New-InboxRule` or MFA events on the account.

## Risks
- The attacker came back about 19 hours after the SOC report on a live session and may do so again until sessions are revoked.
- Payment fraud: the rule is set to forward and hide payment mail, the partner reports two invoices paid this week, and we have not seen evidence either way.
- Other mailboxes (finance first) have not been checked.
- The SOC report sat unread in the partner's shared inbox. Confirm they have seen this update, and call if there is no acknowledgement.

## Suggestions offered to the partner
Phishing-resistant MFA for people who handle payments; number matching with additional context; a call-back routine for "help desk" calls; two-person approval for unusual payments; how reports reach someone quickly. All are in the call brief as offers. No response yet.

## Not in the KB
None. Every step in the updates comes from `revoke-sessions-and-reset-password.md`, `remove-malicious-inbox-rule.md`, `prevent-payment-fraud-after-bec.md`, `review-mfa-methods.md` or `recognize-fake-help-desk-calls.md`.
