**Subject:** T-001 Harbor Lane: attacker likely still in Jordan Reyes's mailbox. Please start now and let's call

Hi Ryan,

Short answer to both questions: assume the attacker is still in Jordan's account, and the first thing to do is block sign-in, reset the password and revoke sessions in Entra.

## What happened
- **Is the attacker still in the account?** Treat it as yes. The logs show they signed in again at 2:15 a.m. Central on Wednesday, 9 December [2026-12-09T08:15:33Z] without an MFA prompt. They read mail until 2:37 a.m. [08:37:58Z]. The logs we have show no activity from them after that, but nothing shows their session ended, the password was changed or the rule was removed.
- **How they got in.** From 6:41 a.m. Central on Tuesday, 8 December [2026-12-08T12:41:07Z], 11 MFA prompts were sent to Jordan from 203.0.113.45, a hosting provider (Northvale Cloud Hosting). At 7:03 a.m. [13:03:52Z] a prompt was approved and the attacker was in.
- **The call Jordan took.** You told us a caller posing as your help desk asked Jordan to read out "the number on the screen", and Jordan did. That fits the sign-in: approval came about five minutes after the last failed prompt. We can't prove from the logs that the call caused it, and it was not you. We are treating the account as compromised.
- **The rule.** At 7:11 a.m. [13:11:26Z] the attacker created an inbox rule named ".". It forwards mail containing "invoice;payment;remittance;wire;ACH;bank details" to jr.ap.archive@mailstore.example.com, moves it to RSS Feeds and marks it read.
- **Mail access.** The logs show the attacker opening mail in Jordan's mailbox on both days. They don't show which messages.
- **Wider compromise.** The logs we have show no other user signing in from 203.0.113.45 and no other rule like this one. The Windows events we checked show no sign of compromise on Jordan's PC (HLA-WS-04).

## What we've done
- Investigated the logs and confirmed the compromise.
- Checked the other users and the endpoint logs (see above).
- Written the steps below from our knowledge base. We can't make changes in Harbor Lane's Microsoft 365 tenant, so these steps need your admin account.

## What you need to do
**Now**
1. **Block sign-in, reset the password, revoke sessions** (KB: revoke-sessions-and-reset-password). In the Entra admin center, clear **Account enabled**, reset the password with a temporary one, then **Revoke sessions**. This ends the attacker's session, which is what let them back in at 2:15 a.m. If the account syncs from on-premises AD, reset it there. Give Jordan the new password by phone, not email. Jordan will be signed out everywhere. Please tell them first.
2. **Review Jordan's MFA methods before you unblock** (KB: review-mfa-methods). Delete any method Jordan doesn't recognise, and check Entra audit logs for "User registered security info" since 7:03 a.m. Tuesday. An attacker can add their own.
3. **Remove the rule, after step 1** (KB: remove-malicious-inbox-rule). Otherwise they can recreate it. Run `Get-InboxRule -Mailbox jordan.reyes@harborlane.example.com -IncludeHidden | Format-List Name,Description,Enabled,ForwardTo,ForwardAsAttachmentTo,RedirectTo,MoveToFolder,MarkAsRead,DeleteMessage,SubjectOrBodyContainsWords` and keep the output. Then `Remove-InboxRule -Mailbox jordan.reyes@harborlane.example.com -Identity ".."`, re-run the first command, and check `Get-Mailbox -Identity jordan.reyes@harborlane.example.com | Format-List ForwardingSmtpAddress,ForwardingAddress,DeliverToMailboxAndForward`.
4. **Vendor payments: Priya's question** (KB: prevent-payment-fraud-after-bec). Yes, Priya should be concerned. The rule has been sending payment-related mail to the attacker and hiding it since 7:11 a.m. Tuesday. Ask the finance team to hold any change to vendor bank details and to list every payment made or scheduled since 7:03 a.m. Tuesday, including the two invoices you mention (partner-reported). Confirm each with the vendor by phone on a number from their own records, not from a recent email. If a payment went to an account the vendor doesn't recognise, call the bank right away. Speed matters for any recall.

**Today**
5. **Run a message trace** for mail sent to jr.ap.archive@mailstore.example.com (KB: remove-malicious-inbox-rule, step 9). This shows what has left. We can't say what was taken until it runs. Have Jordan check the RSS Feeds folder for vendor replies they never saw.
6. **Follow up on the call** (KB: recognize-fake-help-desk-calls). Ask Jordan what else the caller asked for or was given (remote access? software?), and whether anyone else got a call. Don't blame Jordan. Tell us right away if the answer is yes. Send staff the short warning in the KB.
7. **Check other mailboxes for new rules, finance first** (KB: remove-malicious-inbox-rule, caveats). The logs we have show no sign the attacker reached anyone else, but attackers often take more than one account.
8. **Watch Jordan's sign-ins over the next day** (KB: revoke-sessions-and-reset-password, step 7) for anything further from 203.0.113.45.

**This week**
9. **Check number matching and additional context** are on for Microsoft Authenticator, and move finance staff to a passkey or other phishing-resistant method (KB: review-mfa-methods). Reading out a number can't help an attacker once there is nothing to read out.
10. **Keep the payment controls in place** (KB: prevent-payment-fraud-after-bec): confirm bank-detail changes by phone, and have two people approve unusual payments for the next few weeks. If any payment was fraudulent, report it to the bank and to IC3 (ic3.gov). Consider telling key vendors about the compromise.

## What happens next
- This is Critical, so we'd like a call. Thanks for offering this morning. Please bring whoever can use the Entra and Exchange admin centers. We'll walk steps 1 to 4 and agree who does what.
- Our next update will come by 11:04 a.m. Central on Wednesday, 9 December [2026-12-09T17:04:00Z].
- Once steps 1 and 3 are done, tell us. We'll check the sign-in and audit logs for any further activity from 203.0.113.45.
- We can't say yet what mail was forwarded, or whether the invoices were affected. The message trace and the vendor calls will answer that.

SOC Support
