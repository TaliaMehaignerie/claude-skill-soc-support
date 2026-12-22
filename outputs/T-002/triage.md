# Triage record: T-002

| Field | Value |
| --- | --- |
| Category | `suspicious_sign_in` |
| Severity | Low |
| Severity basis | Low criterion: "Alert explained by known, legitimate activity (for example, a VPN the user has used for months)". Noah's history with the VPN covers the 31 days the logs cover (2026-11-10 to 2026-12-10), not months. No modifier applied: the ticket does not say Noah's account is finance, executive or administrator, and the logs show no active compromise. |
| Confidence | Medium: the logs are consistent with Noah using his own VPN and show nothing pointing the other way, but Noah has not confirmed it. The partner only says Noah hasn't left Chicago "as far as we know". |
| Affected | `noah.brennan@lindgrenortiz.example.com` (sign-ins and mailbox activity reviewed). No other user reviewed in depth. |
| Attacker access now | No sign of it in the logs we have; not confirmed by the user. As of 2026-12-10T14:54:07Z (Noah's latest event in either log source). |

## Summary
The impossible-travel alert pairs a Chicago sign-in with an Amsterdam sign-in 40 minutes later. The Amsterdam address is an exit server of Driftline VPN, a commercial VPN. Across the whole 31 days of sign-in logs, Noah signed in 66 times from two Driftline addresses, on 21 different days, alongside his ordinary Chicago sign-ins, and the audit log shows no sign of mailbox tampering. This looks like a false positive, but only Noah can confirm that he uses a VPN.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-10T13:22:41Z | Successful `OfficeHome` browser sign-in from `198.51.100.140` (Chicago, Illinois, US). MFA "Previously satisfied". | log:entra_signins 2026-12-10T13:22:41Z |
| n/a | `198.51.100.140` is a residential connection (Prairie Cable, AS64504). Noah signed in from it from the first day of the logs (2026-11-10T13:52:58Z). | ip_intel; log:entra_signins 2026-11-10T13:52:58Z |
| 2026-12-10T14:02:17Z | Successful Microsoft Teams sign-in from `192.0.2.81` (Amsterdam, North Holland, NL). MFA "Previously satisfied". | log:entra_signins 2026-12-10T14:02:17Z |
| n/a | `192.0.2.81` is a commercial VPN exit server (Driftline VPN, AS64506), shared by the service's customers. `192.0.2.80` is the same provider and ASN. | ip_intel |
| 2026-12-10T14:31:00Z | SOC finding reported; no SOC actions taken. | ticket:soc_finding |
| 2026-11-10T13:52:58Z / 2026-11-10T14:52:30Z | The first day in the logs shows the same pattern: a Chicago sign-in from `198.51.100.140`, then an Amsterdam sign-in from `192.0.2.80` 59 minutes later. | log:entra_signins |
| 2026-11-10T14:52:30Z to 2026-12-06T03:46:39Z | 36 sign-ins from `192.0.2.80`, all Noah. | log:entra_signins (query by IP) |
| 2026-11-11T03:20:52Z to 2026-12-10T14:26:02Z | 30 sign-ins from `192.0.2.81`, all Noah. | log:entra_signins (query by IP) |
| 2026-11-10 to 2026-12-10 | Provider count: 66 sign-ins from the two Driftline addresses combined (36 + 30), on 21 different UTC dates. I reviewed Noah's whole sign-in history and found no other Driftline address. Neither address appears for any other account in the sign-in logs. | log:entra_signins; ip_intel |
| 2026-11-10 to 2026-12-10 | Noah's VPN and Chicago sign-ins use the same kinds of client: Windows Edge 131 browser, Outlook 16.0.18129 desktop, and the Teams desktop client. | log:entra_signins |
| 2026-12-10T14:20:24Z to 2026-12-10T14:54:07Z | After the alert's second sign-in, `192.0.2.81` shows ordinary Outlook sync (`MailItemsAccessed`) and SharePoint `FileAccessed` events on project files (`Fulton Lofts - Code Review.docx`, `Riverwalk Library - Schematic Design.pdf`). The same files and activity types appear from the same address on earlier days (for example 2026-11-24T20:01:04Z, 2026-12-08T20:04:06Z). | log:m365_audit |
| 2026-12-10T14:54:07Z | Noah's last event in the audit log. The last sign-in in either source for Noah is 2026-12-10T14:26:02Z. | log:m365_audit; log:entra_signins |
| 2026-12-10T15:20:00Z | Partner asks whether to reset Noah's password and sign him out, and says Claire (office manager) is worried; says Noah hasn't left Chicago "as far as we know". | ticket:partner_message |

## Beyond the SOC report
- The pattern is not new. The alert's Chicago-then-Amsterdam jump also happens on 2026-11-10, and Noah's Driftline sign-ins run across the whole month.
- A second Driftline address, `192.0.2.80`, is in Noah's history; the SOC finding listed only `192.0.2.81`.
- No new activity after the SOC report's `reported_at` (2026-12-10T14:31:00Z) looks unusual: Noah's later events are the same ordinary activity as before. The logs end at 2026-12-10T14:59:07Z (another user's event).
- Other Chicago addresses in Noah's history: `198.51.100.130` is the Lindgren & Ortiz office connection (Loop Metro Fiber, business); `198.51.100.150` and `198.51.100.151` are Great Lakes Mobile (mobile) and show iPhone Outlook sign-ins.

## Ruled out
- The logs we have show no sign of new inbox rules, forwarding, mailbox permission changes, security-info or MFA registrations, password resets or app consents. I searched the audit log for `New-InboxRule`, `Set-InboxRule`, `Enable-InboxRule`, `UpdateInboxRules`, `Set-Mailbox`, `New-TransportRule`, `Add-MailboxPermission`, `Update user.`, `Add registered security info`, `User registered security info`, `Reset user password.`, `Consent to application.` and `Add app role assignment` for any user and found none.
- The logs we have show no failed sign-ins for Noah and no sign-ins from a hosting-tagged address.
- Endpoint logs are not available for this ticket (log sources: `entra_signins`, `m365_audit`), so endpoint compromise is neither confirmed nor ruled out.
- A `FileModified` on `Payroll Schedule 2026.xlsx` at 2026-12-09T21:16:16Z came from the office address `198.51.100.130`, not from either alert address. We saw no link to this alert.

## Unknown
- Whether Noah uses Driftline VPN himself. Only Noah can confirm; the partner can ask him.
- How MFA was met on the Amsterdam sign-ins. Every Noah sign-in in the logs, including each address's first, shows "Previously satisfied", so the logs don't show an MFA prompt.
- Whether other mailboxes are affected. Only Noah's mailbox activity was reviewed in depth.
- How far back Noah's VPN use goes. The logs start on 2026-11-10, so say "in the 31 days of logs we have", not "for months".
