# Handoff note: T-002

| Field | Value |
| --- | --- |
| Status | Waiting on partner: Noah's confirmation that he uses a VPN |
| Severity / owner | Low / SOC Support (`suspicious_sign_in`), medium confidence |
| Last partner contact | 2026-12-10T15:20:00Z, ticket created by email (Maya Okafor, Kestrel Ridge IT) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff (no call brief: Low) |
| Next check | 2026-12-14T15:20:00Z (ticket created_at plus 2 business days) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Ask Noah whether he uses a VPN (Driftline VPN) | Partner (Kestrel Ridge IT) | now |
| Reply with Noah's answer | Partner | today |
| If Noah doesn't recognise it: reset password, revoke sessions, review MFA (`revoke-sessions-and-reset-password.md`) | Partner | immediately on his answer |
| Review the reply; close as false positive, or reclassify as BEC or identity compromise and re-rate | SOC Support | by 2026-12-14T15:20:00Z |
| Note the VPN on the client's record so the next analyst recognises it (KB step 7). I have no tool to do this. | SOC Support | after confirmation |

## What the next shift should check first
1. Has Noah (via Maya) confirmed the VPN? If not, ask again.
2. Query `entra_signins` and `m365_audit` for `noah.brennan` after 2026-12-10T14:54:07Z. Look for new inbox rules, forwarding, MFA registrations, any other account signing in from `192.0.2.81`, or a sign-in from a hosting-tagged address.

## Risks
- If Noah does not use the VPN, the account has had sessions from `192.0.2.81` since 2026-11-11T03:20:52Z, and MFA was satisfied by existing sessions each time. Reclassify at once.
- The logs start at 2026-11-10T13:52:58Z, so history before that is unknown.
- Only sign-in and audit logs were available; no endpoint evidence was reviewed.

## Suggestions offered to the partner
- A company VPN with dedicated addresses could be added as a trusted named location, if Claire wants fewer alerts. Told not to trust Driftline's shared address. No response yet.
- If the same alert recurs, send feedback to Detection Engineering.

## Not in the KB
None.
