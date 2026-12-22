# Handoff note: T-002

| Field | Value |
| --- | --- |
| Status | Waiting on partner: Noah to confirm whether he uses Driftline VPN |
| Severity / owner | Low / SOC Support |
| Last partner contact | 2026-12-10T15:20:00Z, by email (ticket `created_at`, from Maya Okafor, Kestrel Ridge IT) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff (no call brief: severity is Low) |
| Next check | 2026-12-14T15:20:00Z (`created_at` plus Low's next_check of 2 business days; the ticket was created on a Thursday). The session date is 2026-12-22, which is later than this time, so confirm the timing before sending. |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Ask Noah whether he uses Driftline VPN on his work computer | Partner (Maya, Kestrel Ridge IT) | now |
| If Noah says no or isn't sure: revoke sessions and reset password together, review MFA methods (`revoke-sessions-and-reset-password.md`) | Partner | now, only if needed |
| Reply with Noah's answer; mark partner-reported | Partner | today |
| On a "yes": close as a likely false positive and note Driftline VPN (`192.0.2.80`, `192.0.2.81`) on the client's record (`impossible-travel-and-vpns.md`, step 7) | SOC Support | on reply |
| On a "no": reclassify (see routing) and re-review the audit log | SOC Support | on reply |
| Send feedback to Detection Engineering that the alert recurs for this user; only after the partner's ticket is handled | SOC Support | after close |

## What the next shift should check first
1. Has Maya replied with Noah's answer? Treat it as partner-reported, not as a log fact.
2. Query `entra_signins` for `noah.brennan` after 2026-12-10T14:59:07Z for any address outside `198.51.100.130`, `198.51.100.140`, `198.51.100.150`, `198.51.100.151`, `192.0.2.80` and `192.0.2.81`. Query `m365_audit` for new inbox rules, forwarding or MFA changes on any user.

## Risks
- If Noah doesn't use Driftline, the 66 sign-ins over 31 days mean an attacker could have had access for the whole month, with a working session now. That would be Critical, and MFA reads "Previously satisfied" on every sign-in, so the logs don't show how it was met.
- If the partner resets the password without revoking sessions, existing sessions keep working.
- Claire (office manager) is worried. If the answer is slow, she may push for a lockout during Noah's deadline.

## Suggestions offered to the partner
- If the client wants fewer alerts, worth considering a company VPN with dedicated addresses, which can then be trusted as a named location; offered as a one-line suggestion in the technician update. The reason: the same alert pattern recurs for Noah. Please don't trust Driftline's addresses (`impossible-travel-and-vpns.md`, Caveats). No response from the partner yet.

## Not in the KB
None. Every step comes from `impossible-travel-and-vpns.md` or `revoke-sessions-and-reset-password.md`.
