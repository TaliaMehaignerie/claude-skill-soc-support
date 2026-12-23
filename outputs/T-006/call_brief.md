# Call-prep brief: T-006

**Call:** Jim Whelan, account manager, Clearpath IT Solutions  ·  **Severity:** High  ·  **Call is:** recommended (also offered because the partner is upset)

## Purpose
Jim is upset that the CFO's laptop was isolated and wants it released this morning. A call lets us explain why it must stay isolated and give Jim words for the controller.

## The one thing they must agree to
Keep `NFB-LT-03` isolated and get Diane working from another computer or Microsoft 365 in a browser now, rather than asking for release before cleanup is confirmed.

## Three key facts
1. The laptop opened `Q4_Accruals_Final.xlsm` at 2:46 p.m. Eastern Wednesday 30 December (19:46 UTC). A macro started hidden PowerShell that contacted `203.0.113.60` (Vltava Hosting, Prague, hosting provider, no prior connections from Northgate Freight). We isolated at 2:49 p.m. (19:49 UTC).
2. The malware created scheduled task `\OneDriveSyncHelper` at 2:47 p.m. (19:47:52 UTC). It has launched `upd.dll` every hour since isolation (17 times, latest 7:47 a.m. Thursday, 12:47 UTC), and isolation blocked each connection attempt. The SOC finding doesn't mention it.
3. In the logs we have, no sign-in from `203.0.113.60`, and no `diane.prescott` sign-in after 9:38 a.m. Wednesday (14:38 UTC). We have not checked other computers or mail.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Why did you isolate without calling us? | We don't have a record in this ticket of what contact was attempted, so check before the call. Don't invent a reason. Isolation is the SOC's immediate action when a detection shows malicious activity that could continue or spread (KB). Acknowledge the impact first, and don't apologize for isolating. |
| Can you release it now? | Not yet. The task would resume with network access. Release happens after cleanup, plus a full hour of logs with no launches (KB: `release-host-isolation.md`). No release time can be promised. |
| How long will cleanup take? | We can't give a time. Removal runs through the SOC agent, which works during isolation. Who runs it is not confirmed in this draft: confirm before the call. |
| Was anything stolen? | Unknown. In the logs we have, two connections to `203.0.113.60` were allowed before isolation (19:47:03Z and 19:48:05Z). We can't see what was exchanged. Don't say no data was taken. |
| Is the attacker in Microsoft 365? | In the Entra logs we reviewed, no sign-in from `203.0.113.60`. That is not proof for every account. |
| Is it a false positive? | No. The logs directly show the macro, the hidden PowerShell and the persistence. |

## Remediation steps to walk through
1. Keep the host isolated (KB: `release-host-isolation.md`, "Before releasing").
2. Keep Diane working from another computer or Microsoft 365 on the web (KB: "Keeping the user working meanwhile").
3. Reset Diane's password, as a precaution (KB: same section).
4. Remove the task and file through the SOC agent: `Get-ScheduledTask -TaskName "\OneDriveSyncHelper"`, then `Unregister-ScheduledTask -TaskName "\OneDriveSyncHelper" -Confirm:$false`, then delete `C:\Users\diane.prescott\AppData\Local\Temp\upd.dll` (KB steps 2 and 3). Task name is as shown in event 4698; confirm the exact name with `Get-ScheduledTask` first.
5. Recheck the logs: no launches and no blocked connections for more than an hour (KB step 4). Release after that.

## Suggestions for the partner (optional)
- Worth considering: checking who else received the email carrying `Q4_Accruals_Final.xlsm`, because the logs we have don't show where it came from or who else got it. (Not in the KB: analyst to confirm.)
- Worth considering: a short reminder to staff about macro-enabled attachments, as this incident started from one. (Not in the KB: analyst to confirm.)

## Don't say
- That no data was taken, or that the attacker never got in.
- A release time, or that cleanup is already done.
- That the alert is a false positive.
- Why no call was made before isolation, unless confirmed.
- Anything about who sent the email: not reviewed.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (for example, how Diane got the email).
- Next update due by 2026-12-31T17:20:00Z (12:20 p.m. Eastern).
