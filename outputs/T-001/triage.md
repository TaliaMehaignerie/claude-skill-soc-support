# Triage record: T-001

| Field | Value |
| --- | --- |
| Category | `business_email_compromise` |
| Severity | Critical |
| Severity basis | Matrix Critical criteria met: (1) "Attacker has a working session or credentials right now": `203.0.113.45` re-entered the account on 2026-12-09T08:15:33Z by token claim, with no new MFA prompt; (2) "persistence that moves money or data (for example, a mail-forwarding rule)": inbox rule `..` created 2026-12-08T13:11:26Z. Modifier: the partner reports two invoices paid this week, but Critical is the top level, so there is nothing to raise. |
| Confidence | High: the logs directly show the MFA-fatigue sign-ins, the rule creation and the return visit, and nothing points the other way. |
| Affected | `jordan.reyes@harborlane.example.com` (Harbor Lane Accounting). Jordan's role is not stated in the ticket or logs. No other user or host shows attacker activity in the logs reviewed. |
| Attacker access now | Yes, as far as the logs show, as of 2026-12-09T08:37:58Z (last attacker event). Nothing in the logs shows sessions revoked, the password reset or the rule removed. |

## Summary
The attacker, using `203.0.113.45` (a hosting provider), got Jordan's MFA approved after 11 prompts and, at 2026-12-08T13:11:26Z, created a rule `..` that forwards payment-related mail to `jr.ap.archive@mailstore.example.com`. They came back at 2026-12-09T08:15:33Z on an existing session and read mail until 08:37:58Z, after the SOC report. The partner reports (not in the logs) that Jordan read out a number to a caller posing as the MSP's help desk, and that Harbor Lane paid two invoices this week. Every fix is in Harbor Lane's Microsoft 365; the endpoint logs we have show no sign of compromise.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-07T14:51:31Z onward | Jordan's normal sign-ins come from `198.51.100.24` (Milwaukee; `business`; "Harbor Lane Accounting office connection") | log:entra_signins 2026-12-07T14:51:31Z; ip_intel |
| 2026-12-08T12:41:07Z | First of 11 MFA push prompts for Jordan from `203.0.113.45` (Ashburn, VA; Linux Chrome user agent). `203.0.113.45` is Northvale Cloud Hosting, AS64500, tag `hosting`, "No prior sign-ins from this tenant" | log:entra_signins 2026-12-08T12:41:07Z; ip_intel |
| 2026-12-08T12:41:07Z to 12:58:46Z | All 11 prompts fail with error 500121: 9 "did not respond", 2 "user declined the authentication" (12:49:54Z, 12:51:46Z) | log:entra_signins 2026-12-08T12:58:46Z |
| 2026-12-08T13:03:52Z | MFA completed by mobile app notification from `203.0.113.45`, 4m 53s after the last failed prompt | log:entra_signins 2026-12-08T13:03:52Z |
| 2026-12-08T13:06:03Z | `One Outlook Web` sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token" | log:entra_signins 2026-12-08T13:06:03Z |
| 2026-12-08T13:08:17Z, 13:10:30Z | `MailItemsAccessed` from `203.0.113.45` via OWA (28 and 24 items) | log:m365_audit 2026-12-08T13:08:17Z |
| 2026-12-08T13:11:26Z | `New-InboxRule` named `..`: `SubjectOrBodyContainsWords` = `invoice;payment;remittance;wire;ACH;bank details`; `ForwardTo` = `jr.ap.archive@mailstore.example.com`; `MoveToFolder` = `RSS Feeds`; `MarkAsRead` = True; `StopProcessingRules` = True | log:m365_audit 2026-12-08T13:11:26Z |
| 2026-12-08T13:35:40Z, 14:02:25Z | `MailItemsAccessed` from `203.0.113.45` (20 and 18 items) | log:m365_audit 2026-12-08T14:02:25Z |
| 2026-12-08T13:38:00Z | SOC finding reported | ticket:soc_finding |
| Tuesday 2026-12-08, early (no time given) | Jordan told the partner that, after many sign-in notifications, a caller claiming to be the MSP's help desk asked for "the number on the screen" and Jordan read it out | ticket:partner_message |
| 2026-12-09T00:12:45Z | Jordan, Outlook on iPhone, `198.51.100.78` (Milwaukee, Meridian Wireless, `mobile`) | log:entra_signins 2026-12-09T00:12:45Z; ip_intel |
| 2026-12-09T08:15:33Z | `One Outlook Web` sign-in from `203.0.113.45`, "MFA requirement satisfied by claim in the token", authMethod "Previously satisfied" | log:entra_signins 2026-12-09T08:15:33Z |
| 2026-12-09T08:17:15Z, 08:25:09Z, 08:37:58Z | `MailItemsAccessed` from `203.0.113.45` via OWA (26, 27 and 8 items). Last attacker event in the logs | log:m365_audit 2026-12-09T08:37:58Z |
| 2026-12-09T16:04:00Z | Partner replies: the report sat unread in their shared inbox until this morning; Priya (managing partner) asks about two invoices paid this week | ticket:partner_message |

## Beyond the SOC report
- **Attacker returned after the report.** The 2026-12-09T08:15:33Z sign-in used a token claim, not a new MFA prompt, so a session from the first compromise was still valid about 19 hours after the SOC report. This is why a password reset alone will not stop it.
- The SOC finding did not list the rule's keywords or `StopProcessingRules` = True (log:m365_audit 2026-12-08T13:11:26Z).
- Two of the 11 prompts were declined by the user, not just unanswered (log:entra_signins).
- The successful approval at 13:03:52Z came 4m 53s after the last denied prompt. That fits the partner-reported call but cannot confirm it.
- The attacker read mail both before the rule existed (13:08:17Z, 13:10:30Z) and after it.

## Ruled out
- The logs we have show no sign-ins or audit events from `203.0.113.45` for any user other than Jordan (entra_signins and m365_audit queried by IP).
- The logs we have show no `Send` from `203.0.113.45`. All `Send` events from 2026-12-08T12:00:00Z onward come from `198.51.100.24`.
- Operations queried from 2026-12-08T12:00:00Z (`Set-Mailbox`, `Add-MailboxPermission`, `Add-MailboxFolderPermission`, `Set-InboxRule`, transport rules, consent to application) returned nothing beyond the one `New-InboxRule`. Other operation types were not queried.
- Windows logs: all `jordan.reyes` events on `HLA-WS-04` from 2026-12-08T12:00:00Z, and all hosts' 4688 events from 2026-12-08T14:45:34Z, show only Outlook, Word, Excel, Acrobat, Teams, Edge, notepad and `svchost`. The logs we have show no sign of endpoint compromise or a remote-access tool. Other hosts' events before 14:45:34Z on 2026-12-08 were read from the first 100 events returned, which ran to 14:45:33Z.
- `198.51.100.78` (mobile carrier, Milwaukee, 2026-12-09T00:12:45Z) looks like ordinary mobile use. Jordan has not confirmed it.

## Unknown
- How the attacker got the password. The prompts only start after a correct password, so it was known before 12:41:07Z. The logs can't say how; a credential-leak check would help.
- Whether any mail has actually been forwarded. Only a message trace for `jr.ap.archive@mailstore.example.com` can show it.
- What was in the roughly 150 items accessed (sum of `OperationCount` values from `203.0.113.45`), and whether the two invoices paid this week were affected.
- Whether the attacker added an MFA method. The log sources here carry no "User registered security info" events, so the Entra authentication methods page must be checked.
- Whether other mailboxes are affected. No other mailbox's rules were checked.
- Jordan's role (whether Jordan handles payments), and the phone number and time of the call.
