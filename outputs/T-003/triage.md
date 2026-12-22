# Triage record: T-003

| Field | Value |
| --- | --- |
| Category | `unauthorized_remote_access` |
| Severity | High |
| Severity basis | Matrix High criterion "Unapproved remote-access tool installed or running" (example: "unknown ScreenConnect client installed from a browser download"). Critical not met: the logs show one host and no sign of spread or of a path to money or data. No raise modifier applied: nothing we saw shows `tasha.greene` is finance, an executive or an administrator. The partner's request not to isolate is not a reason to lower it. |
| Confidence | high: logs directly show the install from a browser download, an outbound connection to a hosting provider, and reconnaissance commands run by the tool's service; nothing in the logs points the other way. The partner has not yet said whether the tool is theirs. |
| Affected | `PVC-FD-02` (front desk check-in computer); user `tasha.greene` was signed in |
| Attacker access now | unknown, but it could resume at any moment: the service is set to auto start and was last seen running commands at 2026-12-14T14:31:29Z. The logs we have end there. |

## Summary
A ScreenConnect client was installed as an auto-start `LocalSystem` service on `PVC-FD-02` from an installer named `Pinecrest_Invoice_Portal.ClientSetup.exe` that Edge launched from Downloads. The service connected out to a hosting-provider address in Frankfurt and, about 16 minutes later, ran reconnaissance commands. We can't tell from the logs whether the session is still open. The partner asked us not to isolate the PC; that request goes to Tactical Response, who decide containment.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-14T13:26:27Z / 13:26:54Z | `tasha.greene` has a failed logon (4625, bad password) on `PVC-FD-02`, then a successful interactive logon (4624) 27 seconds later. Looks ordinary. | log:windows_security 2026-12-14T13:26:27Z |
| 2026-12-14T14:12:31Z | `C:\Users\tasha.greene\Downloads\Pinecrest_Invoice_Portal.ClientSetup.exe` starts (4688), parent `msedge.exe`. | log:windows_security 2026-12-14T14:12:31Z |
| 2026-12-14T14:12:44Z | The installer starts `msiexec.exe /i "C:\Users\tasha.greene\AppData\Local\Temp\ScreenConnect\25.4.12.9331\setup.msi" /qn` (4688), a silent install. | log:windows_security 2026-12-14T14:12:44Z |
| 2026-12-14T14:13:09Z | New service `ScreenConnect Client (5c1e8f2a9b7d4e60)` installed (7045): auto start, `LocalSystem`, image path contains `h=relay.helpdesk-portal.example.com&p=8041`. | log:windows_system 2026-12-14T14:13:09Z |
| 2026-12-14T14:13:11Z | Service reported running (7036). | log:windows_system 2026-12-14T14:13:11Z |
| 2026-12-14T14:13:15Z | `ScreenConnect.ClientService.exe` makes an outbound connection (5156) to `203.0.113.88` port 8041. This is the only event in the logs involving that IP. | log:windows_security 2026-12-14T14:13:15Z |
| n/a | `203.0.113.88`: Frankfurt, DE, AS64509, Coldharbor Hosting, tagged hosting; "Virtual server hosting provider. No prior connections from this client." | ip_intel |
| 2026-12-14T14:27:40Z | `ScreenConnect.WindowsClient.exe "RunRole" "a91c6e" "User"` started by the service (4688). | log:windows_security 2026-12-14T14:27:40Z |
| 2026-12-14T14:29:05Z | `cmd.exe /c whoami /all`, parent `ScreenConnect.ClientService.exe` (4688). | log:windows_security 2026-12-14T14:29:05Z |
| 2026-12-14T14:29:48Z | `cmd.exe /c systeminfo`, same parent. | log:windows_security 2026-12-14T14:29:48Z |
| 2026-12-14T14:30:21Z | `cmd.exe /c net localgroup administrators`, same parent. | log:windows_security 2026-12-14T14:30:21Z |
| 2026-12-14T14:31:29Z | `cmd.exe /c net user`, same parent. Last event we have on `PVC-FD-02`. | log:windows_security 2026-12-14T14:31:29Z |
| 2026-12-14T14:40:00Z | SOC reports the finding; `soc_actions_taken` is "None." | ticket:soc_finding |
| 2026-12-14T15:05:00Z | Ticket created. Partner asks whether to worry, says Copperline does a lot of remote support for Pinecrest, and asks us not to isolate the PC because it is the front desk check-in computer in a busy morning. | ticket:partner_message |
| 2026-12-10 to 2026-12-14 | The service on every Pinecrest computer in the logs is `TidePool Agent` (7036, running each morning), alongside Windows Update and Print Spooler. We can't tell from the logs who owns it. No `ScreenConnect` service appears before 14:13:09Z. | log:windows_system |
| n/a | Process starts from the installer through a silent MSI, a hidden service and shell commands from the service are how this kind of tool is used by intruders; a Downloads installer with a browser as parent means someone downloaded it, not that tooling deployed it. | kb:verify-unknown-remote-access-tool.md |

## Beyond the SOC report
- The SOC finding covers the install only. The logs also show the service's outbound connection (`203.0.113.88`, Coldharbor Hosting) and four reconnaissance commands between 14:29:05Z and 14:31:29Z, run by the tool's service. These are the first-look commands the KB describes as an intruder getting their bearings.
- The logs show a hands-on session ran at least those commands. We don't know what happened between 14:13:15Z and 14:27:40Z, or after 14:31:29Z.

## Ruled out
- The logs we have show no `ScreenConnect` service or process on any other Pinecrest computer (`PVC-FD-01`, `PVC-OFFICE-01`, `PVC-OFFICE-02`, `PVC-EXAM-01` to `PVC-EXAM-04`) up to 14:31:29Z. We have not checked beyond the log window.
- The logs we have show no new account creation, scheduled-task creation or other new service on `PVC-FD-02` after the install. The ScreenConnect service is the persistence.
- The failed logon at 13:26:27Z followed by a success is a normal-looking typo; the Edge launch on `PVC-EXAM-04` at 14:12:37Z (user `devon.hart`) is ordinary and unrelated in the logs.

## Unknown
- Whether the tool is the partner's or a vendor's: the partner hasn't said. Their records would answer it.
- How the installer reached `tasha.greene` (email, website, phone call). The filename `Pinecrest_Invoice_Portal.ClientSetup.exe` looks like a lure, but the logs don't show its origin. Asking the user would answer it.
- Whether the session is still open, and what the attacker saw, copied or changed. We have no log after 14:31:29Z and no file-access or network-volume data. Tactical Response's investigation would answer this.
- Whether the attacker had `tasha.greene`'s password or only the installed service. Not shown.
