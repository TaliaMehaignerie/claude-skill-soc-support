# Triage record: T-001

| Field | Value |
| --- | --- |
| Category | business_email_compromise |
| Severity | Critical |
| Severity basis | Matrix Critical criteria met: (1) "Attacker has a working session or credentials right now": a sign-in from 203.0.113.45 at 2026-12-09T08:15:33Z, after the SOC report, with no new MFA prompt. (2) "Attacker has set up persistence that moves money or data (for example, a mail-forwarding rule)": rule ".." created 2026-12-08T13:11:26Z. Critical is the top level, so the finance and money-moved modifiers cannot raise it further. The partner says two invoices were paid this week (partner-reported), so Critical should not be lowered until payments are checked. |
| Confidence | high: the logs directly show the MFA-fatigue sequence, the hosting-provider sign-in, the forwarding rule and the return visit, and nothing points the other way. |
| Affected | jordan.reyes@harborlane.example.com (mailbox). No other user showed activity from 203.0.113.45 in the logs we have. Jordan's workstation HLA-WS-04 shows no sign of compromise. |
| Attacker access now | yes (assumed), as of 2026-12-09T08:37:58Z, the last attacker activity in the logs. Nothing in the logs shows sessions revoked, the account blocked or the rule removed. |

## Summary
An attacker got into Jordan Reyes's Microsoft 365 account on 2026-12-08 after a burst of MFA prompts. Jordan then approved a prompt (13:03:52Z), and Jordan told the partner that a caller posing as the MSP's help desk had asked them to read out "the number on the screen" (partner-reported). The attacker created a rule that forwards payment-related mail to an external address and hides it. They came back at 2026-12-09T08:15:33Z without an MFA prompt and read more mail, so the session was still valid after the SOC report. The partner reports two invoices were paid this week, so vendor payments need checking.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-08T12:41:07Z to 12:58:46Z | 11 failed MFA prompts (errorCode 500121) to jordan.reyes from 203.0.113.45 (Ashburn, VA; Linux browser). 9 went unanswered; 2 were declined (12:49:54Z, 12:51:46Z). | log:entra_signins |
| 2026-12-08T13:03:52Z | Successful sign-in to OfficeHome from 203.0.113.45, "MFA completed in Azure AD", method "Mobile app notification". This came 5 min 6 s after the last failed prompt. | log:entra_signins |
| 2026-12-08T13:03:56Z | UserLoggedIn audit event from 203.0.113.45. | log:m365_audit |
| 2026-12-08T13:06:03Z | One Outlook Web session from 203.0.113.45, "MFA requirement satisfied by claim in the token". | log:entra_signins |
| 2026-12-08T13:08:17Z, 13:10:30Z | MailItemsAccessed (Bind, Client=OWA;Action=ViaProxy) from 203.0.113.45; OperationCount 28 and 24. | log:m365_audit |
| 2026-12-08T13:11:26Z | New-InboxRule "..": SubjectOrBodyContainsWords "invoice;payment;remittance;wire;ACH;bank details"; ForwardTo jr.ap.archive@mailstore.example.com; MoveToFolder "RSS Feeds"; MarkAsRead True; StopProcessingRules True. From 203.0.113.45. | log:m365_audit |
| 2026-12-08T13:35:40Z, 14:02:25Z | More MailItemsAccessed from 203.0.113.45 (OperationCount 20 and 18), after the rule was created. | log:m365_audit |
| 2026-12-08T13:38:00Z | SOC reported the finding. SOC actions taken: none. | ticket:soc_finding |
| 2026-12-09T08:15:33Z | Sign-in from 203.0.113.45 to One Outlook Web, "MFA requirement satisfied by claim in the token", no new prompt. | log:entra_signins |
| 2026-12-09T08:17:15Z, 08:25:09Z, 08:37:58Z | MailItemsAccessed from 203.0.113.45 (OperationCount 26, 27, 8). Last attacker activity in the logs. | log:m365_audit |
| 2026-12-09T14:26:47Z to 15:31:38Z | Jordan's own sign-ins continue from 198.51.100.24 (the office). No block or sign-out is visible. | log:entra_signins |
| n/a | 203.0.113.45: Northvale Cloud Hosting, AS64500, tag "hosting", "No prior sign-ins from this tenant." | ip_intel |
| n/a | 198.51.100.24: Lakeshore Fiber Business, "Harbor Lane Accounting office connection." 198.51.100.78 (Jordan's iPhone sign-in at 2026-12-09T00:12:45Z): Meridian Wireless, tag "mobile". | ip_intel, log:entra_signins |
| Tuesday, 8 Dec (early) | Jordan received many sign-in notifications, then a caller claiming to be the MSP's help desk asked Jordan to read out "the number on the screen", and Jordan did. The partner says it was not them. | ticket:partner_message (partner-reported) |
| week of 2026-12-07 | Harbor Lane "paid two invoices this week". | ticket:partner_message (partner-reported) |

## Beyond the SOC report
- **The attacker came back.** At 2026-12-09T08:15:33Z (2:15 a.m. Central) they signed in again without an MFA prompt, using a token claim, and read mail until 08:37:58Z. The SOC finding does not mention this. It is consistent with the session from 8 December still being valid.
- **Mail was read after the rule was created.** MailItemsAccessed events continued at 13:35:40Z and 14:02:25Z on 8 December, and on 9 December.
- The rule also sets StopProcessingRules and covers "remittance", "wire", "ACH" and "bank details", beyond the "payment-related keywords" in the SOC summary.
- The fake help-desk call (partner-reported) explains how the MFA prompt was approved. The 5-minute gap before the successful sign-in fits that account, but the logs alone do not prove it.

## Ruled out
- The logs we have show no sign of 203.0.113.45 touching any user other than jordan.reyes, in either entra_signins or m365_audit.
- The logs we have show no other inbox rules like this one. The only other New-InboxRule is elena.marsh's "Vendor newsletters" at 2026-12-07T15:22:10Z, from the office IP 198.51.100.24. It moves newsletters from news@officesupply.example.com to a folder, which is ordinary.
- Endpoint: the windows_security events we checked (4624, 4625, 4688, 4720, 4722, 4728, 4732, 4697, 7045, from 2026-12-08T12:00:00Z) show no sign of compromise on HLA-WS-04 or elsewhere. Jordan's events there are ordinary (Outlook, Word, Excel, Acrobat, notepad, svchost). I saw no remote-access tool, no new accounts and no new services. The single 4625 failures, each followed by a successful 4624 within about a minute, are ordinary.

## Unknown
- How the attacker got Jordan's password. MFA prompts normally follow a correct password, so they likely had it already. The password-reset record and any phishing mail would show how.
- Whether any mail was actually forwarded, and what. A message trace for jr.ap.archive@mailstore.example.com would show this. MailItemsAccessed shows access, not content.
- Whether the two invoices were affected. Only the finance team and the vendors can confirm.
- What else the caller asked for or was given, and whether other staff were called.
- Whether the attacker registered an MFA method. The m365_audit source holds no "User registered security info" events, but it may not carry Entra directory audit logs. Check Entra audit.
- Whether the rule is still in place. No removal appears in the logs we have, which stop at about 2026-12-09T15:59:35Z.
