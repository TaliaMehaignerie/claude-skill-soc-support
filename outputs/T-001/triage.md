# Triage record: T-001

| Field | Value |
| --- | --- |
| Category | `business_email_compromise` |
| Severity | Critical |
| Severity basis | Matrix Critical criteria met: (1) "Attacker has a working session or credentials right now": `203.0.113.45` signed in again at 2026-12-09T08:15:33Z using the earlier session and read mail until 2026-12-09T08:37:58Z. (2) "Attacker has set up persistence that moves money or data (for example, a mail-forwarding rule)": inbox rule `..`. Modifier: the partner says two invoices were paid this week, which would raise a level, but Critical is the top level. Nothing in the logs shows Jordan's role. |
| Confidence | high: the logs directly show the sign-in, the rule and the return visit, and nothing points the other way. What the rule actually forwarded is unknown. |
| Affected | `jordan.reyes@harborlane.example.com` (Harbor Lane Accounting). No other user or host shows signs of compromise in the logs we have. |
| Attacker access now | Presumed yes, as of 2026-12-09T08:37:58Z (last event from `203.0.113.45`). Nothing in the logs shows sessions revoked or the rule removed. |

## Summary
After 11 unapproved MFA prompts, an attacker on a hosting-provider IP got into Jordan Reyes's account at 2026-12-08T13:03:52Z and created a rule at 13:11:26Z that forwards payment-related mail to an external address and hides it. They came back at 2026-12-09T08:15:33Z with the existing session, with no new MFA prompt, and read mail again. The partner says Jordan read out a number to a caller on Tuesday morning, which fits. The partner also says two invoices were paid this week.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-07T14:51:31Z to 2026-12-07T15:51:40Z | Jordan's usual sign-ins from `198.51.100.24` (Milwaukee, Harbor Lane office connection) | log:entra_signins; ip_intel |
| 2026-12-08T12:41:07Z to 2026-12-08T12:58:46Z | 11 MFA prompts from `203.0.113.45` (Ashburn, Virginia) not approved: 9 unanswered, 2 declined (12:49:54, 12:51:46) | log:entra_signins |
| 2026-12-08 | `203.0.113.45`: AS64500, Northvale Cloud Hosting, tagged hosting, no prior sign-ins from this tenant | ip_intel |
| 2026-12-08T13:03:52Z | Successful sign-in from `203.0.113.45`, "MFA completed in Azure AD", method Mobile app notification | log:entra_signins |
| 2026-12-08T13:06:03Z | `One Outlook Web` from `203.0.113.45`, "MFA requirement satisfied by claim in the token" | log:entra_signins |
| 2026-12-08T13:08:17Z, 13:10:30Z | `MailItemsAccessed` from `203.0.113.45` via OWA (28 and 24 items) | log:m365_audit |
| 2026-12-08T13:11:26Z | `New-InboxRule` named `..`: `SubjectOrBodyContainsWords` = `invoice;payment;remittance;wire;ACH;bank details`, `ForwardTo` = `jr.ap.archive@mailstore.example.com`, `MoveToFolder` = `RSS Feeds`, `MarkAsRead` = `True`, `StopProcessingRules` = `True` | log:m365_audit |
| 2026-12-08T13:35:40Z, 14:02:25Z | More `MailItemsAccessed` from `203.0.113.45` (20 and 18 items) | log:m365_audit |
| 2026-12-08T13:38:00Z | SOC report; no SOC actions taken | ticket:soc_finding |
| 2026-12-09T08:15:33Z | Sign-in to `One Outlook Web` from `203.0.113.45`, "MFA requirement satisfied by claim in the token", after the SOC report | log:entra_signins |
| 2026-12-09T08:17:15Z, 08:25:09Z, 08:37:58Z | `MailItemsAccessed` from `203.0.113.45` via OWA (26, 27 and 8 items). 08:37:58Z is the last event from this IP in our logs | log:m365_audit |
| 2026-12-09T14:26:47Z to 2026-12-09T15:31:38Z | Jordan's own sign-ins from `198.51.100.24`, all "Previously satisfied" | log:entra_signins |
| 2026-12-09T16:04:00Z | Partner says Jordan got sign-in notifications early Tuesday, then a caller claiming to be the MSP help desk asked for "the number on the screen" and Jordan read it out. Partner-reported, not in the logs | ticket:partner_message |
| 2026-12-09T16:04:00Z | Partner says Harbor Lane paid two invoices this week. Partner-reported; nothing links them to the rule | ticket:partner_message |

## Beyond the SOC report
- The attacker returned after the SOC report (2026-12-09T08:15:33Z to 08:37:58Z). The SOC finding does not mention this. The sign-in was satisfied by a claim in the token, so the 2026-12-08 session was still valid about 19 hours later. A password reset alone would not end it.
- Nothing in the logs we have shows `Remove-InboxRule`, a password reset or a session revocation.
- Jordan's own sign-ins from the office IP continue through 2026-12-09T15:31:38Z, still "Previously satisfied". This is weak evidence that sessions have not been revoked.

## Ruled out
- The logs we have show no sign-in from `203.0.113.45` for any user other than Jordan (`entra_signins` and `m365_audit`).
- The logs we have show no other inbox rule changes for Jordan. Elena Marsh's `Vendor newsletters` rule (2026-12-07T15:22:10Z, from `198.51.100.24`) moves newsletters from `news@officesupply.example.com` to a folder with no forwarding. It is ordinary.
- Jordan's sign-in at 2026-12-09T00:12:45Z from `198.51.100.78` (Outlook for iPhone, Milwaukee, Meridian Wireless, tagged mobile) fits normal phone use.
- Windows security logs for all hosts show no sign of endpoint compromise: no account creation, service install, scheduled task or log-clear events (4720, 4722, 4724, 4728, 4732, 4672, 4697, 4698, 7045, 1102, 4648, 4776, 4768, 4769: 0 matches). The activity on `HLA-WS-04` (Jordan's workstation) is ordinary: Office, Edge, Teams, Acrobat and `svchost`. The few 4625 failures are single events from `127.0.0.1` on other hosts, mostly followed by a success.
- The logs we have show no `Send` events from `203.0.113.45`. Every `Send` is from `198.51.100.24`.

## Unknown
- How the attacker got Jordan's password. The prompts only started after a correct password. Entra password and credential history, or Jordan's account of any phishing, would answer this.
- Whether the rule forwarded any mail. A message trace for `jr.ap.archive@mailstore.example.com` would show it. Forwarded mail does not appear as `Send` events in our logs.
- Whether either paid invoice is linked to the attacker. Finance would need to confirm each with the vendor.
- Whether the caller asked for anything beyond the number, such as remote access. Jordan would need to say.
- Whether the attacker added an MFA method. Our log sources include no Entra registration events; Entra audit logs would answer this.
- Whether sessions have been revoked since 2026-12-09T15:53Z (the end of our log data).
- Whether Jordan handles payments. Nothing in the ticket or logs says.
