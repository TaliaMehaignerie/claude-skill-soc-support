# Triage record: T-006

| Field | Value |
| --- | --- |
| Category | `product_behavior` (partner disputes a SOC action; the underlying detection is real) |
| Severity | Medium |
| Severity basis | Matrix Medium criteria: "Detection already acted on (host isolated, process killed) with no sign of further access" and "Partner disputes or questions a SOC action that affects their business". Modifier not applied: the account is a finance executive's (CFO), but the raise applies when the account is "actively compromised and/or not yet contained". The host is network-isolated and every outbound attempt since isolation was blocked (5157). Raise if that changes (see routing). |
| Confidence | High for the malware execution and persistence: the logs directly show them and nothing points the other way. Not established: what the two pre-isolation connections transferred. |
| Affected | Host `NFB-LT-03`; user `diane.prescott@northgatefreight.example.com` (CFO, per ticket:soc_finding). Other hosts and mailboxes not checked: only the Windows Security and Entra sign-in sources were available. |
| Attacker access now | No sign of it, as of 2026-12-31T12:47:58Z (latest event): every outbound attempt since isolation was blocked. The malware is still set to relaunch every hour. |

## Summary
Excel opened a macro file from an Outlook attachment on `NFB-LT-03`, which started hidden PowerShell and connected to a hosting-provider IP. The SOC isolated the host three minutes after the file opened. The SOC finding did not mention that a scheduled task, `\OneDriveSyncHelper`, was created before isolation and has relaunched the malware every hour since; each launch's connection was blocked. The host should not be released until that task and its file are removed.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-30T19:46:12Z | `EXCEL.EXE` (parent `OUTLOOK.EXE`) opened `Q4_Accruals_Final.xlsm` from `C:\Users\diane.prescott\AppData\Local\Microsoft\Windows\INetCache\Content.Outlook\X7Q2M9K1\` | log:windows_security 2026-12-30T19:46:12Z (4688) |
| 2026-12-30T19:46:51Z | `powershell.exe -NoP -W Hidden -enc ...` started, parent `EXCEL.EXE` | log:windows_security 2026-12-30T19:46:51Z (4688) |
| 2026-12-30T19:47:03Z | `powershell.exe` outbound to `203.0.113.60:443`, allowed | log:windows_security 2026-12-30T19:47:03Z (5156) |
| 2026-12-30T19:47:40Z | `rundll32.exe C:\Users\diane.prescott\AppData\Local\Temp\upd.dll,Start`, parent `powershell.exe` | log:windows_security 2026-12-30T19:47:40Z (4688) |
| 2026-12-30T19:47:52Z | Scheduled task `\OneDriveSyncHelper` created: runs `rundll32.exe C:\Users\diane.prescott\AppData\Local\Temp\upd.dll,Start` every hour (`PT1H`) | log:windows_security 2026-12-30T19:47:52Z (4698) |
| 2026-12-30T19:48:05Z | `rundll32.exe` outbound to `203.0.113.60:443`, allowed | log:windows_security 2026-12-30T19:48:05Z (5156) |
| 2026-12-30T19:49 (SOC gives the time to the minute) | SOC isolated `NFB-LT-03` and terminated the PowerShell and rundll32 processes | ticket:soc_finding |
| 2026-12-30T20:47:52Z to 2026-12-31T12:47:52Z | `rundll32.exe` relaunched by `svchost.exe` with the same `upd.dll` command line, once an hour, 17 times | log:windows_security (4688) |
| 2026-12-30T20:47:57Z to 2026-12-31T12:47:58Z | After each relaunch, outbound `rundll32.exe` to `203.0.113.60:443` was blocked, 17 times (5157); latest 2026-12-31T12:47:58Z | log:windows_security (5157) |
| n/a | `203.0.113.60` is Vltava Hosting (AS65538), Prague, tagged hosting; no prior connections from this client | ip_intel |
| 2026-12-28T13:32:04Z to 2026-12-30T14:38:16Z | Diane's nine Entra sign-ins: all from `198.51.100.240` (Northgate office connection, Peachtree Business Fiber) or `198.51.100.241` (Magnolia Wireless, mobile); Atlanta; MFA "Previously satisfied" | log:entra_signins; ip_intel |
| 2026-12-31T13:20:00Z | Partner asks why the laptop was isolated, says nobody called first, and asks for release this morning | ticket:partner_message |
| n/a | KB: release only after remediation; check for persistence (4698) and blocked repeat connections (5157); SOC removes it through its agent; verify for more than one hourly cycle | kb:release-host-isolation.md |

## Beyond the SOC report
- The `\OneDriveSyncHelper` task (4698 at 2026-12-30T19:47:52Z) is not in the SOC finding. The SOC finding says the PowerShell and rundll32 processes were terminated; the task relaunched `rundll32.exe` 17 times afterward.
- Two outbound connections to `203.0.113.60` were allowed before isolation (19:47:03Z, 19:48:05Z). What was sent or received is unknown.

## Ruled out
- The Entra sign-in logs we have show no sign-in from `203.0.113.60`, and none by Diane after 2026-12-30T14:38:16Z. Other users' sign-ins after 2026-12-30T19:00:00Z are from `198.51.100.240` or `198.51.100.241`.
- The Windows Security logs we have show `203.0.113.60` only on `NFB-LT-03`.
- The logs we have show no allowed (5156) connection to `203.0.113.60` after isolation.

## Unknown
- What the two pre-isolation connections sent or received: the logs show the connections, not their content.
- Whether other Northgate staff received `Q4_Accruals_Final.xlsm`: no mail audit source is available for this ticket. A mailbox or message-trace search would answer it.
- Who sent the email and how it reached Diane: not in the logs we have.
- Whether Diane's password was exposed: not shown either way. The malware ran under her account, which is why the KB advises a reset.
