# Triage record: T-001

| Field | Value |
| --- | --- |
| Category | `business_email_compromise` |
| Severity | Critical |
| Severity basis | Critical criteria met: (1) "Attacker has a working session or credentials right now": the attacker IP signed in again at 2026-12-09T08:15:33Z using an existing token, with no new MFA prompt. (2) "Attacker has set up persistence that moves money or data (for example, a mail-forwarding rule)": inbox rule `..` forwards to `jr.ap.archive@mailstore.example.com`. Modifier: the partner reports two invoices were paid this week, which would raise severity one level, but Critical is already the top level. No modifier lowers it. |
| Confidence | High: the logs directly show the sign-in, the rule and the return visit, and nothing points the other way. The fake help-desk call is partner-reported only (see Unknown). |
| Affected | `jordan.reyes@harborlane.example.com` (mailbox and identity). Client: Harbor Lane Accounting. |
| Attacker access now | Unknown, treat as yes. Last attacker activity in the logs: 2026-12-09T08:37:58Z. The logs we have show no session revocation, password reset or rule removal since. |

## Summary
An attacker got past MFA on Jordan Reyes's account from a hosting-provider IP (`203.0.113.45`) after 11 unanswered or declined prompts. They created a hidden inbox rule `..` that forwards payment-related mail to an outside address, moves it to `RSS Feeds` and marks it read. The same IP came back at 2026-12-09T08:15:33Z on an existing session and read mail again, about 19 hours after the SOC report, so remediation had not happened by then. The partner says two invoices were paid this week, and the payments need checking with the vendors.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-08T12:41:07Z to 2026-12-08T12:58:46Z | 11 failed MFA prompts (error 500121) for `jordan.reyes@harborlane.example.com` from `203.0.113.45`, "Mobile app notification". The first at 12:41:07Z and the last at 12:58:46Z. Some are "user did not respond", two are "user declined". | log:entra_signins 2026-12-08T12:41:07Z |
| 2026-12-08T13:03:52Z | Successful sign-in from `203.0.113.45`, "MFA completed in Azure AD", Mobile app notification, Linux/Chrome user agent. | log:entra_signins 2026-12-08T13:03:52Z |
| 2026-12-08T13:06:03Z | `One Outlook Web` sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token". | log:entra_signins 2026-12-08T13:06:03Z |
| 2026-12-08T13:08:17Z | `MailItemsAccessed` from `203.0.113.45`, OperationCount 28, `Client=OWA;Action=ViaProxy`. Further records at 13:10:30Z (24), 13:35:40Z (20) and 14:02:25Z (18). | log:m365_audit 2026-12-08T13:08:17Z |
| 2026-12-08T13:11:26Z | `New-InboxRule` named `..` from `203.0.113.45`: `SubjectOrBodyContainsWords` = `invoice;payment;remittance;wire;ACH;bank details`, `ForwardTo` = `jr.ap.archive@mailstore.example.com`, `MoveToFolder` = `RSS Feeds`, `MarkAsRead` = True, `StopProcessingRules` = True. | log:m365_audit 2026-12-08T13:11:26Z |
| 2026-12-08T13:38:00Z | SOC finding reported. SOC actions taken: none. | ticket:soc_finding |
| 2026-12-09T08:15:33Z | **After the SOC report.** `One Outlook Web` sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token", "Previously satisfied". No new MFA prompt. | log:entra_signins 2026-12-09T08:15:33Z |
| 2026-12-09T08:17:15Z, 08:25:09Z, 08:37:58Z | `MailItemsAccessed` from `203.0.113.45`, OperationCount 26, 27 and 8. 08:37:58Z is the last attacker-IP event in the logs we have. | log:m365_audit 2026-12-09T08:37:58Z |
| 2026-12-09T16:04:00Z | Partner email received. Says the report sat in a shared inbox until the morning, two invoices were paid this week, and Jordan was called by someone claiming to be the MSP help desk. | ticket:partner_message |
| n/a | `203.0.113.45`: AS64500, Northvale Cloud Hosting, tag `hosting`, "No prior sign-ins from this tenant." | ip_intel |

## Beyond the SOC report
- **The attacker came back.** The 2026-12-09T08:15:33Z sign-in and the three `MailItemsAccessed` records after it are not in the SOC finding. The attacker reused an existing session rather than answering a new MFA prompt, so a password reset alone would not have ended it (kb:revoke-sessions-and-reset-password.md).
- **Mailbox reads.** The SOC finding mentions the rule but not the seven `MailItemsAccessed` records from the attacker IP (13:08:17Z, 13:10:30Z, 13:35:40Z and 14:02:25Z on 8 Dec; 08:17:15Z, 08:25:09Z and 08:37:58Z on 9 Dec). They show the mailbox was read, not which messages.
- **Fake help-desk call (partner-reported).** The partner says Jordan got a call early Tuesday, after many sign-in notifications, from someone claiming to be the MSP's help desk, and read out "the number on the screen". The logs show the prompt burst and a successful MFA completion at 13:03:52Z, which is consistent with this. The logs do not show the call or when it happened.

## Ruled out
- The logs we have show no other user signing in from `203.0.113.45`: `entra_signins`, `m365_audit` and `windows_security` return only Jordan's account for that IP (`windows_security`: no events).
- The logs we have show no other new or changed inbox rules from the attacker IP. The only other `New-InboxRule` in the data is `Vendor newsletters` for `elena.marsh@harborlane.example.com` on 2026-12-07T15:22:10Z from the office IP `198.51.100.24`. It moves newsletters to a folder and does not forward, so it looks ordinary.
- The logs we have show no MFA-method registration, password-reset or mailbox-permission events. I queried several such operation names. I can't tell whether this source records them, so confirm in the Entra admin center.
- Endpoint: for `HLA-WS-04` (Jordan's workstation, 2026-12-08T11:00:00Z to 2026-12-09T16:04:00Z), the logs we have show ordinary logons (`127.0.0.1`) and ordinary processes (Outlook, Word, Acrobat, notepad, `EXCEL.EXE /dde`, `svchost.exe -k netsvcs -p`) and no remote-access tools. `EXCEL.EXE /dde` and the `svchost` line also appear on other workstations before the incident, so I am not treating them as evidence. I reviewed only the first 50 of 206 `windows_security` events across all hosts, so this is not a full endpoint check.
- `198.51.100.24` is tagged as the Harbor Lane office connection (Lakeshore Fiber Business). `198.51.100.78` is a mobile carrier (Meridian Wireless) and matches Jordan's iPhone Outlook sign-in at 2026-12-09T00:12:45Z. Jordan's other sign-ins are from these two IPs and look normal.

## Unknown
- How the attacker got the password. The logs begin at the MFA stage. Entra sign-in history for 7 to 8 December, or a phishing review of Jordan's mail, would help.
- Whether the fake help-desk call happened as described, and whether the caller asked for anything else, such as remote access. Ask Jordan on the call.
- What mail was forwarded to `jr.ap.archive@mailstore.example.com`. The audit data shows the rule exists, not that any message was sent. A message trace is needed.
- Which messages were read. `MailItemsAccessed` shows counts, not content.
- Whether the two paid invoices were affected. Only the vendors and the bank can say.
- Whether the attacker has returned since 2026-12-09T08:37:58Z. The logs we have show nothing later, but that is not proof.
