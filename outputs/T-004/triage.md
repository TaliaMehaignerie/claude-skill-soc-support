# Triage record: T-004

| Field | Value |
| --- | --- |
| Category | `identity_and_endpoint_compromise` |
| Severity | Critical |
| Severity basis | Matrix Critical criteria met: "Attacker has a working session or credentials right now (stolen token in use)" and "Compromise spans more than one area, such as an endpoint and an identity". No modifier applied (already the top level). The ticket does not say whether Alyssa Moreno handles finance, so no finance modifier is claimed. |
| Confidence | high: logs directly show the infostealer activity on `BWP-LT-07` and the same session ID reused from a new IP; nothing in the logs points the other way. |
| Affected | User `alyssa.moreno@brightwaterpm.example.com`; host `BWP-LT-07`; Brightwater Property Management SharePoint and Exchange mailbox |
| Attacker access now | unknown, treat as yes. Last attacker activity in the logs: 2026-12-15T09:44:33Z. The SOC finding says no actions were taken, so nothing we have seen shows the stolen session `cd5c7b51-96d6-4fff-93a9-7367d32b0fb2` has been revoked. |

## Summary
On Thursday 2026-12-10 an infostealer (`nvhelper.exe`) on `BWP-LT-07` zipped Alyssa Moreno's Edge cookies and saved logins and connected to a hosting-provider address. On 2026-12-15 at 09:12:44Z the same browser session ID from Thursday's MFA sign-in was used from a new residential IP, with no MFA prompt. That session downloaded 38 files and searched the mailbox for payment terms. The two alerts are connected, and the session has not been shown to be revoked.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-10T15:38:12Z | Alyssa signs in to OfficeHome from `198.51.100.200` (Denver, Brightwater office connection), MFA by mobile app notification, session ID `cd5c7b51-96d6-4fff-93a9-7367d32b0fb2` | log:entra_signins 2026-12-10T15:38:12Z; ip_intel |
| 2026-12-10T15:41:05Z | `PDFPro_Setup_2026.exe` runs from `C:\Users\alyssa.moreno\Downloads\`, parent `msedge.exe` | log:windows_security 2026-12-10T15:41:05Z |
| 2026-12-10T15:41:20Z | `nvhelper.exe --silent` starts from `C:\Users\alyssa.moreno\AppData\Roaming\NvContainer\`, parent `PDFPro_Setup_2026.exe` | log:windows_security 2026-12-10T15:41:20Z |
| 2026-12-10T15:41:31Z | Hidden `powershell.exe` (parent `nvhelper.exe`) runs `Compress-Archive` on the Edge `Cookies` and `Login Data` files into `$env:TEMP\e5.zip` | log:windows_security 2026-12-10T15:41:31Z |
| 2026-12-10T15:41:48Z | `nvhelper.exe` makes an outbound connection to `203.0.113.120` port 443 (Northvale Cloud Hosting, Ashburn, hosting tag). The logs do not show what was sent. | log:windows_security 2026-12-10T15:41:48Z (event 5156); ip_intel |
| 2026-12-10T15:58:00Z | SOC endpoint agent quarantines `nvhelper.exe`; partner closes the ticket on 2026-12-11 | ticket:soc_finding (related_findings) |
| 2026-12-11T17:05:33Z | `MpCmdRun.exe -Scan -ScanType 2` runs on `BWP-LT-07` (consistent with the partner's full scan) | log:windows_security 2026-12-11T17:05:33Z |
| 2026-12-15T09:12:44Z | Sign-in to SharePoint from `203.0.113.150` (Aurora, residential, Front Range Broadband, new to tenant). "MFA requirement satisfied by claim in the token", same session ID `cd5c7b51-96d6-4fff-93a9-7367d32b0fb2`, user agent Chrome/129 (Alyssa's usual is Edge 131) | log:entra_signins 2026-12-15T09:12:44Z; ip_intel |
| 2026-12-15T09:13:44Z to 09:37:38Z | 38 `FileDownloaded` events from `203.0.113.150`, including `Owner Payout Bank Details.xlsx` (09:15:00Z), `Elmwood Court - Lease Applications.zip` (09:15:47Z), `Larkspur Flats - Tenant Ledger 2026.xlsx` (09:16:14Z) and `Security Deposit Register.xlsx` (09:17:01Z) | log:m365_audit |
| 2026-12-15T09:38:50Z | Second sign-in from `203.0.113.150` to One Outlook Web, same session ID, token claim again | log:entra_signins 2026-12-15T09:38:50Z |
| 2026-12-15T09:39:59Z, 09:41:32Z, 09:42:33Z | Mailbox searches from `203.0.113.150` for `wire`, `bank details`, `ACH` | log:m365_audit |
| 2026-12-15T09:44:33Z | `MailItemsAccessed` (Bind, `OperationCount` 17) from `203.0.113.150`. Last attacker event seen. | log:m365_audit 2026-12-15T09:44:33Z |
| 2026-12-15T14:05:00Z | SOC reports the sign-in; SOC actions taken: none | ticket:soc_finding |
| 2026-12-15T16:30:00Z | Partner says Alyssa told them she was asleep at 2 a.m. and did not touch the laptop; partner says the malware ticket was closed after a clean scan | ticket:partner_message |

## Beyond the SOC report
- The SOC finding did not link the sign-in to the earlier alert. The logs do: the session ID in the 2026-12-15 sign-ins is the one created by Alyssa's own MFA sign-in on 2026-12-10T15:38:12Z, three minutes before the infostealer ran. The stolen cookies fit this (KB: `respond-to-infostealer.md`).
- The infostealer ran a command aimed at the Edge `Cookies` and `Login Data` files, then connected out. The saved passwords may be exposed as well; the logs cannot show this.
- The mailbox searches were for `wire`, `bank details` and `ACH`, and `Owner Payout Bank Details.xlsx` was among the downloads. This points at payment information. It does not show money moved.

## Ruled out
- The logs we have show no sign-in from `203.0.113.150` for any other user (`entra_signins` queried by IP: two events, both Alyssa's).
- In `m365_audit` we found no `New-InboxRule`, `Set-InboxRule`, `UpdateInboxRules`, `Set-Mailbox`, `Add-MailboxPermission`, `User registered security info`, `Update user` or `Consent to application` events. Caveat: that source may not carry Entra registration events, so MFA-method changes are not ruled out.
- The logs we have show no activity from `203.0.113.150` after 2026-12-15T09:44:33Z (`m365_audit` from 09:45:00Z; `entra_signins` reviewed to 2026-12-15T15:55:46Z).
- On `BWP-LT-07` the logs we have show no `nvhelper.exe` restart, scheduled task (4698) or new service (7045) after the 2026-12-10 events, through 2026-12-15T14:47:45Z. Only `203.0.113.120` was checked across other computers (one event, `BWP-LT-07`); other computers were not reviewed in full.
- Ordinary activity, not treated as suspicious: Alyssa's sign-ins from `198.51.100.200` (Brightwater's office connection, used by many staff); one iPhone Outlook sign-in on 2026-12-11T01:35:27Z from `198.51.100.211` (Denver); local logons showing `127.0.0.1`, including one failed logon and a success 33 seconds later on 2026-12-10 (reads like a typo); and on 2026-12-15 a logon at 14:48:33Z, a `FileModified` on `Payroll Schedule 2026.xlsx` at 14:53:23Z and a `Send` at 15:12:08Z, all from `198.51.100.200`. We have not confirmed these with Alyssa.

## Unknown
- Whether the contents of `e5.zip` left the laptop, and whether saved passwords were taken. The logs show only the connection. Tactical Response or a forensic review of the laptop would answer this.
- What the 17 accessed mail items were, and whether the attacker acted on any payment information. The partner and Brightwater would need to check payment and bank-detail requests.
- Whether the attacker is still signed in. Sign-in logs after revoke would answer this.
- How `PDFPro_Setup_2026.exe` reached the laptop beyond being run from Downloads with Edge as parent.
- Whether any MFA method was added (needs Entra audit logs).
