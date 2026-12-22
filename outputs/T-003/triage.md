# Triage record: T-003

| Field | Value |
| --- | --- |
| Category | `unauthorized_remote_access` |
| Severity | High |
| Severity basis | Matrix High criterion "Unapproved remote-access tool installed or running"; the matrix example "unknown ScreenConnect client installed from a browser download" matches. No modifier applied: nothing in the ticket or logs says `tasha.greene` is finance, an executive or an administrator, and the partner reports no money or data leaving. The partner's request not to isolate is not a reason to lower it (matrix `never_lower_because`). |
| Confidence | High: the logs directly show the install, the relay on a hosting-provider address and the commands run afterward, and nothing points the other way. The partner has not yet answered "is this your tool?". The recorded partner tool is TidePool (`TidePoolAgent`), a different product. |
| Affected | Host `PVC-FD-02` (front desk check-in PC); user `tasha.greene` (signed in; the installer ran under this account) |
| Attacker access now | Unknown, as of 2026-12-14T14:31:29Z (last event seen on `PVC-FD-02`). The service is set to start automatically and no removal event appears in the logs we have. |

## Summary
An installer named `Pinecrest_Invoice_Portal.ClientSetup.exe`, started by Microsoft Edge from the Downloads folder, installed a ScreenConnect client service on `PVC-FD-02`. The service connected to a relay on a hosting-provider address in Germany, and about 16 minutes later it ran reconnaissance commands. The logs we have show nothing after 14:31:29Z, but they can't show whether the connection is still open.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-14T13:26:27Z | Failed logon (bad password) for `tasha.greene` on `PVC-FD-02`, event 4625, then success at 13:26:54Z, event 4624. Local logon type 2; the same pattern appears for other users. Looks routine. | log:windows_security 2026-12-14T13:26:27Z |
| 2026-12-14T14:12:31Z | `C:\Users\tasha.greene\Downloads\Pinecrest_Invoice_Portal.ClientSetup.exe` started by `msedge.exe` (event 4688), run as `tasha.greene` | log:windows_security 2026-12-14T14:12:31Z |
| 2026-12-14T14:12:44Z | Installer started `msiexec.exe /i "C:\Users\tasha.greene\AppData\Local\Temp\ScreenConnect\25.4.12.9331\setup.msi" /qn` (silent install) | log:windows_security 2026-12-14T14:12:44Z |
| 2026-12-14T14:13:09Z | New service `ScreenConnect Client (5c1e8f2a9b7d4e60)` (event 7045), `LocalSystem`, auto start, relay `h=relay.helpdesk-portal.example.com`, `p=8041` | log:windows_system 2026-12-14T14:13:09Z |
| 2026-12-14T14:13:11Z | Service running (event 7036) | log:windows_system 2026-12-14T14:13:11Z |
| 2026-12-14T14:13:15Z | Outbound connection from `ScreenConnect.ClientService.exe` to `203.0.113.88` port 8041 (event 5156). This is the only event involving that address in the logs. | log:windows_security 2026-12-14T14:13:15Z |
| (n/a) | `203.0.113.88`: Coldharbor Hosting, AS64509, Frankfurt, DE, tagged `hosting`. "No prior connections from this client." | ip_intel |
| 2026-12-14T14:27:40Z | `ScreenConnect.WindowsClient.exe "RunRole" "a91c6e" "User"` started by the service | log:windows_security 2026-12-14T14:27:40Z |
| 2026-12-14T14:29:05Z | `cmd.exe /c whoami /all`, parent `ScreenConnect.ClientService.exe` | log:windows_security 2026-12-14T14:29:05Z |
| 2026-12-14T14:29:48Z | `cmd.exe /c systeminfo`, same parent | log:windows_security 2026-12-14T14:29:48Z |
| 2026-12-14T14:30:21Z | `cmd.exe /c net localgroup administrators`, same parent | log:windows_security 2026-12-14T14:30:21Z |
| 2026-12-14T14:31:29Z | `cmd.exe /c net user`, same parent. Last event seen on `PVC-FD-02`. | log:windows_security 2026-12-14T14:31:29Z |
| 2026-12-14T14:40:00Z | SOC reports the finding; "SOC actions taken: None." | ticket:soc_finding |
| 2026-12-14T15:05:00Z | Partner asks whether this is a worry and asks us not to isolate the PC (front desk check-in, busy morning). The partner says they do a lot of remote support for Pinecrest. | ticket:partner_message |
| (n/a) | Partner's recorded remote-management tool is TidePool (service `TidePoolAgent`). It appears daily on all eight Pinecrest PCs in the System log. | ticket:partner (onboarding record), log:windows_system |
| (n/a) | KB: an installer run from Downloads with a browser parent means someone downloaded it, and recon commands from the tool's service are "an intruder getting their bearings". | kb:verify-unknown-remote-access-tool.md |

## Beyond the SOC report
The SOC finding stopped at the install. The logs also show the service starting a user-role client at 14:27:40Z, then four reconnaissance commands between 14:29:05Z and 14:31:29Z (user identity, system details, local administrators, local accounts). The `net localgroup administrators` and `net user` commands suggest interest in accounts and privileges. This is hands-on activity, not just an installed tool.

## Ruled out
- The partner's own tool: TidePool is the recorded tool, and this is a second remote-access product with a different relay.
- Spread to other PCs, as far as the System log shows. It has one 7045 event for this service, on `PVC-FD-02` only, across all eight PCs in the logs (10 to 14 December).
- In the Security log we have, there are no events for new accounts or group changes (4720, 4722, 4728, 4732), scheduled tasks (4698) or service installs (4697), and no other connections to `203.0.113.88`.
- The logon failure at 13:26:27Z: one bad password followed by a success 27 seconds later, local logon type 2, the same pattern as other users' logons.

## Unknown
- How the installer reached the PC (an email, a website or a phone call). Not in the logs; the user and partner can say. Partner-reported only until then.
- Whether the connection is still open. There are no events after 14:31:29Z and no removal event. Tactical Response can check from the agent.
- What the person did beyond these commands (files, browser data, credentials).
- Whether any credential or Microsoft 365 account was used. We have no sign-in logs for this ticket, so identity activity is unchecked.
- Whether the partner or a vendor deployed this ScreenConnect client. The partner hasn't answered yet.
