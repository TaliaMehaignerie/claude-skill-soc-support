# Triage record: T-001

| Field | Value |
| --- | --- |
| Category | `business_email_compromise` |
| Severity | Critical |
| Severity basis | Matrix Critical criteria met: (1) "Attacker has a working session or credentials right now": `203.0.113.45` signed in again at 2026-12-09T08:15:33Z and read mail, and no log shows sessions revoked; (2) "Attacker has set up persistence that moves money or data (for example, a mail-forwarding rule)": rule `..` created 2026-12-08T13:11:26Z. Modifier: the partner reports two invoices paid this week (money may have moved), which would raise severity, but Critical is already the top level. Whether Jordan Reyes is a finance account is not in the ticket or logs; the rule's payment keywords suggest the attacker is targeting payments. |
| Confidence | high: the logs directly show the sign-in, the rule and the return visit, and nothing points the other way. |
| Affected | `jordan.reyes@harborlane.example.com` (Harbor Lane Accounting, 9 employees). Workstation `HLA-WS-04` checked, ordinary activity only. |
| Attacker access now | Yes (assumed), as of 2026-12-09T08:37:58Z, the last attacker activity in the logs. No log shows sessions revoked, a password reset or the rule removed. |

## Summary
An attacker got into Jordan Reyes's Microsoft 365 account on 2026-12-08 after 11 MFA prompts, then created inbox rule `..` that forwards payment-related mail to an external address and hides it. The attacker returned at 2026-12-09T08:15:33Z with no new MFA prompt and read mail, which is after the SOC report (2026-12-08T13:38:00Z). The partner says Jordan read a number to a fake help-desk caller and that two invoices were paid this week; the logs do not show whether any mail was forwarded or any payment was affected.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-08T12:41:07Z to 2026-12-08T12:58:46Z | 11 failed MFA attempts (error 500121, "user did not respond" or "user declined") for Jordan from `203.0.113.45` (Ashburn, Virginia), user agent Linux Chrome/130 | log:entra_signins |
| 2026-12-08T13:03:52Z | Successful sign-in from `203.0.113.45`, "MFA completed in Azure AD", method Mobile app notification | log:entra_signins |
| 2026-12-08T13:03:56Z | `UserLoggedIn` from `203.0.113.45` | log:m365_audit |
| 2026-12-08T13:06:03Z | One Outlook Web sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token" | log:entra_signins |
| 2026-12-08T13:08:17Z, 13:10:30Z, 13:35:40Z, 14:02:25Z | `MailItemsAccessed` (Bind, OWA) from `203.0.113.45`, operation counts 28, 24, 20, 18 | log:m365_audit |
| 2026-12-08T13:11:26Z | `New-InboxRule` named `..` from `203.0.113.45`: `SubjectOrBodyContainsWords` = `invoice;payment;remittance;wire;ACH;bank details`; `ForwardTo` = `jr.ap.archive@mailstore.example.com`; `MoveToFolder` = `RSS Feeds`; `MarkAsRead` = True; `StopProcessingRules` = True | log:m365_audit |
| 2026-12-08T13:38:00Z | SOC finding reported | ticket:soc_finding |
| 2026-12-09T08:15:33Z | One Outlook Web sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token", authMethod "Previously satisfied" (no new MFA prompt) | log:entra_signins |
| 2026-12-09T08:17:15Z, 08:25:09Z, 08:37:58Z | `MailItemsAccessed` (Bind, OWA) from `203.0.113.45`, operation counts 26, 27, 8 | log:m365_audit |
| 2026-12-09T16:04:00Z | Partner email: Jordan says a caller claiming to be Bluegate's help desk asked for "the number on the screen" early Tuesday after many sign-in notifications, and Jordan read it out; Bluegate says it was not them. Priya (managing partner) asks about vendor payments; two invoices were paid this week | ticket:partner_message |
| n/a | `203.0.113.45` is AS64500, Northvale Cloud Hosting, tagged hosting; "No prior sign-ins from this tenant" | ip_intel |

## Beyond the SOC report
- The attacker returned on 2026-12-09 (08:15:33Z to 08:37:58Z) and read mail. The SOC finding covers only 2026-12-08.
- The return sign-in needed no new MFA prompt, so the 2026-12-08 session or token was still valid more than 19 hours later.
- The partner's report of a fake help-desk call and of two paid invoices is not in the SOC finding. Both are partner-reported, not log evidence.

## Ruled out
- The logs we have show `203.0.113.45` only on Jordan's account, in both `entra_signins` and `m365_audit`.
- The logs we have show no `Send` from `203.0.113.45`. Jordan's `Send` events come from `198.51.100.24`, the office connection per ip_intel.
- The logs we have show no `New-InboxRule`, `Set-InboxRule`, `Remove-InboxRule`, `Set-Mailbox`, `Add-MailboxPermission`, `Set-TransportRule` or `New-TransportRule` for anyone other than the one `New-InboxRule` above, from 2026-12-08T00:00:00Z onward.
- The logs we have for `HLA-WS-04` (Jordan's workstation) show ordinary activity (Outlook, Teams, Word, Excel, Acrobat, Notepad, `svchost.exe` with parent `services.exe`) and no remote-access tool or unusual process. The other workstations' single 4625 failures are each followed by a normal logon, with no pattern pointing to an attack. No sign of endpoint compromise.
- Jordan's other sign-ins are from `198.51.100.24` (office, business) and `198.51.100.78` (Meridian Wireless, mobile, Milwaukee, an iPhone Outlook sign-in at 2026-12-09T00:12:45Z). They look ordinary.

## Unknown
- How the attacker got Jordan's password. The prompts imply it was known before 2026-12-08T12:41:07Z. The logs don't show how; ask Jordan about phishing mail or reused passwords.
- Whether the help-desk call produced the approval at 2026-12-08T13:03:52Z. The timing fits, but the call time is not in any log.
- Whether any mail was actually forwarded to `jr.ap.archive@mailstore.example.com`. A message trace would show it.
- Whether either of the two paid invoices was affected. Only the finance team and the vendors can say.
- Whether the attacker registered an MFA method. Entra audit events for security-info registration are not among this ticket's log sources, so someone needs to look in the Entra admin center.
- Whether rule `..` still exists. No removal event appears, but the logs don't show the mailbox's current state.
