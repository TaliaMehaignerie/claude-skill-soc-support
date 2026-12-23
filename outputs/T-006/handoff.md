# Handoff note: T-006

| Field | Value |
| --- | --- |
| Status | Waiting on cleanup of `NFB-LT-03` and a partner reply; host stays isolated |
| Severity / owner | High / SOC Support |
| Last partner contact | 2026-12-31T13:20:00Z, by email (Jim Whelan's message; no reply sent yet) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-31T17:20:00Z (ticket created_at plus 4 hours) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the technician update; offer a call | SOC Support | now (within 4 hours of created_at, by 2026-12-31T17:20:00Z) |
| Remove scheduled task `\OneDriveSyncHelper` and delete `C:\Users\diane.prescott\AppData\Local\Temp\upd.dll` through the SOC agent. Who runs this is not confirmed: confirm before telling the partner a time | SOC Support to confirm | today |
| Recheck logs for launches and blocked connections after removal; need more than an hour clean | SOC Support | after removal |
| Release isolation only after the recheck passes | SOC Support | not before the recheck |
| Keep isolation in place; get Diane working elsewhere | Partner (Clearpath) | now |
| Reset Diane's password | Partner (Clearpath) | today |
| Pass the owner update to Northgate Freight's owner | Partner (Jim Whelan) | today |

## What the next shift should check first
1. `windows_security` on `NFB-LT-03`: events 4688 and 5157 from `rundll32.exe` after 2026-12-31T12:47:52Z. The next hourly launch is due about 13:47:52Z. After removal, none should appear for more than an hour.
2. `entra_signins` for `diane.prescott` and for IP `203.0.113.60`. Any success means reclassifying as `identity_and_endpoint_compromise` (Critical, Tactical Response).

## Risks
- If isolation is lifted before cleanup, the hourly task can reach `203.0.113.60`, and the CFO's account and mail are in reach (finance modifier would then raise severity).
- Two connections to `203.0.113.60` were allowed before isolation (19:47:03Z and 19:48:05Z). What was sent or received is unknown, so credentials or files from the laptop may be exposed.
- Partner relationship: Jim says the controller is furious and that nobody called first. Support Leadership if Jim asks for a manager, files a formal complaint or threatens to leave.

## Suggestions offered to the partner
In the call brief only, as offers, not yet raised with the partner: checking who else received the email with `Q4_Accruals_Final.xlsm`, and a staff reminder about macro attachments. No response yet.

## Not in the KB
- Checking who else received the `Q4_Accruals_Final.xlsm` email (message trace): analyst to confirm.
- Staff reminder about macro-enabled attachments: analyst to confirm.
- Who executes the removal through the SOC agent, and whether SOC Support can promise it: the KB says remediation runs through the agent but doesn't say who runs it.
- Forensic review of `upd.dll` and the truncated encoded PowerShell command.
