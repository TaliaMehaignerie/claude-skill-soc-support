# Handoff note: T-006

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation (scheduled task and file removal on `NFB-LT-03`); release request declined for now |
| Severity / owner | Medium / SOC Support |
| Last partner contact | 2026-12-31T13:20:00Z, ticket created by email (Jim Whelan, account manager, Clearpath IT Solutions) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff. No call brief (not Critical or High). |
| Next check | Matrix `next_check` for Medium is the next business day after 2026-12-31T13:20:00Z. Friday 2026-01-01 may be a holiday, so analyst to confirm whether this means 2026-01-01 or Monday 2026-01-04. Sooner if the partner reports removal. |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates (the technician one goes to Jim, the owner one is for him to forward) | SOC Support analyst | Same business day (2026-12-31) |
| Remove scheduled task `\OneDriveSyncHelper`: `Get-ScheduledTask -TaskName "OneDriveSyncHelper"` to confirm, then `Unregister-ScheduledTask -TaskName "OneDriveSyncHelper" -Confirm:$false`, then delete `C:\Users\diane.prescott\AppData\Local\Temp\upd.dll` (kb:release-host-isolation.md; runs through the SOC agent, which keeps working during isolation) | Partner technician at Clearpath | Now |
| Reset password for `diane.prescott@northgatefreight.example.com` as a precaution (kb:release-host-isolation.md) | Partner technician | Now |
| Have Diane work from another computer or Microsoft 365 on the web meanwhile (kb:release-host-isolation.md) | Partner | Now |
| After removal: check for no `rundll32.exe ... upd.dll,Start` launches (4688) and no blocked connections (5157) to `203.0.113.60` for more than one hour, then release the host through the SOC console | SOC Support | After partner confirms removal |
| Decide whether to offer a call (matrix: offer when the partner is upset and a written reply has not settled it) | SOC Support analyst | After the partner replies |

## What the next shift should check first
1. `windows_security` on `NFB-LT-03` since `2026-12-31T12:53:00Z`: the task fires at about :47:52 each hour (next expected `2026-12-31T13:47:52Z`). If launches and blocked 5157 events continue, the task is still there. If they stop for more than an hour after removal, it is gone.
2. Any permitted (5156) connection to `203.0.113.60` from any host, or any Entra sign-in from it or by `diane.prescott` from a new address. Either one means reclassify as `identity_and_endpoint_compromise` and go to Tactical Response.

## Risks
- Releasing the host before cleanup lets the task reach `203.0.113.60` and resume. The partner is under pressure to release it.
- The partner is upset; if they ask for a manager, make a formal complaint or threaten to leave, bring in Support Leadership.
- We don't know what the attacker received in the roughly two minutes of permitted connections before isolation, or what was on the laptop. Don't tell the partner no data was taken.
- The malware ran as the CFO, a finance and executive account; the password may be exposed if it was cached or typed on the laptop. Reset is a KB precaution.

## Suggestions offered to the partner
None in the drafted updates. For the analyst to consider raising on a call, as offers with this incident as the reason: macros blocked on files from email attachments (the macro ran from an Outlook attachment), and agreeing in advance how Clearpath wants to be told before an isolation (the partner complained that nobody called first). Partner has not responded.

## Not in the KB
- Asking the partner to find who sent `Q4_Accruals_Final.xlsm` and whether other mailboxes received it (message trace). This is not in the KB: analyst to confirm. It is not in the drafted updates.
- The note that releasing the host is an action the SOC takes after checking is from the KB article's "Releasing" section, but the exact console steps are not in the KB.
