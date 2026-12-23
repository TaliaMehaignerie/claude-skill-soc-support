# Triage record: T-006

| Field | Value |
| --- | --- |
| Category | `product_behavior` (partner disputes the isolation; the evidence also shows live malware persistence on the host) |
| Severity | High |
| Severity basis | Matrix High criterion "Malware executed but contained to one host": a macro started hidden PowerShell and a scheduled task keeps relaunching the payload. Default for the category is Medium; raised because that criterion is met. Modifier "finance/executive account" considered and **not** applied: it needs the account to be actively compromised and/or not yet contained, and the host's outbound connections are being blocked (event 5157). Analyst to confirm this judgement. |
| Confidence | High: logs directly show the macro chain, the scheduled task and the repeated blocked connections, and nothing points the other way. Whether any data or credentials were taken is unknown. |
| Affected | `NFB-LT-03` (the CFO's laptop); user `diane.prescott@northgatefreight.example.com` (the malware ran as this user) |
| Attacker access now | No sign of a working connection, as of 2026-12-31T12:47:58Z (latest blocked attempt). The persistence is still on the host and still launching hourly. |

## Summary
Excel opened `Q4_Accruals_Final.xlsm` from Outlook, and a macro started hidden PowerShell that connected to `203.0.113.60`, a hosting-provider address. The SOC isolated the host about three minutes later. The partner wants the host released this morning. The logs show a scheduled task, `\OneDriveSyncHelper`, that the SOC finding did not mention. It relaunches `upd.dll` every hour and is still trying to reach `203.0.113.60`; isolation is blocking it. Releasing now would let it reconnect.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-30T19:46:12Z | `EXCEL.EXE` (parent `OUTLOOK.EXE`) opens `Q4_Accruals_Final.xlsm` from `...\INetCache\Content.Outlook\X7Q2M9K1\` (event 4688) | log:windows_security 2026-12-30T19:46:12Z |
| 2026-12-30T19:46:51Z | `powershell.exe -NoP -W Hidden -enc ...` started by `EXCEL.EXE` (event 4688) | log:windows_security 2026-12-30T19:46:51Z |
| 2026-12-30T19:47:03Z | PowerShell outbound to `203.0.113.60:443`, allowed (event 5156) | log:windows_security 2026-12-30T19:47:03Z |
| 2026-12-30T19:47:40Z | `rundll32.exe C:\Users\diane.prescott\AppData\Local\Temp\upd.dll,Start` started by PowerShell (event 4688) | log:windows_security 2026-12-30T19:47:40Z |
| 2026-12-30T19:47:52Z | Scheduled task `\OneDriveSyncHelper` created, repeats every hour (`PT1H`), runs the same `rundll32.exe ...\upd.dll,Start` (event 4698) | log:windows_security 2026-12-30T19:47:52Z |
| 2026-12-30T19:48:05Z | `rundll32.exe` outbound to `203.0.113.60:443`, allowed (event 5156) | log:windows_security 2026-12-30T19:48:05Z |
| 2026-12-30T19:49:00Z | SOC isolated the host and ended the PowerShell and `rundll32` processes | ticket:soc_finding |
| 2026-12-30T20:47:52Z to 2026-12-31T12:47:52Z | `rundll32.exe ...\upd.dll,Start` launched by `svchost.exe` every hour, 17 launches, each followed 2 to 6 seconds later by an outbound attempt to `203.0.113.60:443` logged as event 5157 (blocked). First pair 20:47:52Z / 20:47:57Z; latest pair 12:47:52Z / 12:47:58Z | log:windows_security (hourly) |
| n/a | `203.0.113.60`: Vltava Hosting, Prague, CZ, AS65538, tagged hosting; no prior connections from this client | ip_intel |
| 2026-12-30T13:57:51Z and 14:38:16Z | Diane's last two sign-ins before the macro ran: `198.51.100.240`, Atlanta, MFA "Previously satisfied" | log:entra_signins |
| 2026-12-31T13:20:00Z | Partner asks why the host was isolated, why nobody called first, and for release this morning | ticket:partner_message |

## Beyond the SOC report
- The scheduled task `\OneDriveSyncHelper` (persistence) is not in the SOC finding. Ending the processes at 19:49 UTC did not remove it.
- Two outbound connections to `203.0.113.60` were allowed before isolation (19:47:03Z from PowerShell, 19:48:05Z from `rundll32.exe`). What was sent or received is unknown.
- Hourly blocked attempts since isolation show the persistence is still active and isolation is holding. The next launch would be due about 13:47:52Z.

## Ruled out
- The Entra sign-in logs we have show no sign-in from `203.0.113.60` for any user.
- Diane's sign-ins in those logs (9 events, 2026-12-28 to 2026-12-30) all come from `198.51.100.240` or `198.51.100.241` in Atlanta. None come after the macro ran at 19:46Z.
- The Windows logs we have show contact with `203.0.113.60` only from `NFB-LT-03`.
- No sign of a new service (7045) was looked for separately; the 46 events returned for `NFB-LT-03` over 2026-12-30 to 2026-12-31 contain none.

## Unknown
- Who sent the email and whether anyone else received `Q4_Accruals_Final.xlsm`: there is no mail log source on this ticket. The partner's mail admin would find out.
- What the first two connections carried, and whether credentials or files were taken. Only the allowed connections (19:47:03Z, 19:48:05Z) could have; the logs do not show content.
- Whether anything beyond `\OneDriveSyncHelper` and `upd.dll` was left on the laptop (startup entries were not visible in these logs).
- Whether Diane entered her password anywhere: nothing in the logs shows it.
