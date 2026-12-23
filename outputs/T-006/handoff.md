# Handoff note: T-006

| Field | Value |
| --- | --- |
| Status | Waiting on password reset by partner and on persistence removal; `NFB-LT-03` stays isolated |
| Severity / owner | High / SOC Support |
| Last partner contact | 2026-12-31T13:20:00Z, by email |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-31T17:20:00Z (ticket created_at plus 4 hours) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates | SOC Support | by 2026-12-31T17:20:00Z |
| Offer or hold the call with Jim; required if the update isn't acknowledged by 17:20Z | SOC Support | 2026-12-31T17:20:00Z |
| Remove `\OneDriveSyncHelper` and `upd.dll` through the agent. The matrix doesn't say who runs this: analyst to confirm, and bring in Tactical Response if SOC Support can't | SOC Support (to confirm) | now |
| Reset Diane's password and revoke sessions | Partner | now |
| Tell staff not to open `Q4_Accruals_Final.xlsm`; say whether anyone else received it | Partner | now / today |
| Check whether we notified the partner at isolation time (they say nobody called) | SOC Support | today |
| After removal, check for no launches and no blocked connections for more than an hour, then release | SOC Support | after removal |

## What the next shift should check first
1. `windows_security` on `NFB-LT-03` for events 4688 (`rundll32.exe ...\upd.dll,Start` from `svchost.exe`) and 5157 to `203.0.113.60` after 12:47:52Z. A launch around 13:47:52Z means the task is still there. No new events for more than an hour after removal means it's gone.
2. `entra_signins` for `diane.prescott` after 2026-12-30T19:46Z, and any user from `203.0.113.60`. Today there are none.

## Risks
- Release before removal lets the task reach `203.0.113.60` on its next hourly run. Two connections were already allowed before isolation, so what was taken is unknown.
- The partner is upset and the controller is angry with them, so churn or a formal complaint is possible. Support Leadership if they ask for a manager.
- Severity judgement: I did not apply the finance/executive modifier (Critical) because isolation is blocking the outbound traffic. If you read "not yet contained" as including the live persistence, raise to Critical and the call becomes required.

## Suggestions offered to the partner
Mailbox search for the message that carried `Q4_Accruals_Final.xlsm`, and blocking macros in emailed Office files, both in the call brief. Not yet raised, so no response.

## Not in the KB
- The mailbox search and the macro-blocking suggestion (call brief only).
- Who runs agent-side removal and the exact console steps: the KB says removal runs through the SOC's agent, and the matrix has no rule on who does it.
