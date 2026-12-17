**Subject:** Harbor Lane: attacker was in Jordan's mailbox again early Wednesday, revoke sessions now

Hi Ryan,

Short answers: treat the attacker as still in Jordan Reyes's account, and yes, Priya should have recent payments checked. Do steps 1 and 2 at the same time. The caller was very likely the attacker.

## What happened
- Tuesday 8 December, 6:41 to 6:58 a.m. Central [12:41 to 12:58 UTC]: 11 sign-in prompts from `203.0.113.45`, a hosting provider, went unapproved. At 7:03 a.m. [13:03:52 UTC] one was approved. That fits what you told us about the caller.
- 7:11 a.m. [13:11:26 UTC]: the attacker created an inbox rule named `..`. It forwards mail containing invoice, payment, remittance, wire, ACH or bank details to `jr.ap.archive@mailstore.example.com`, moves it to RSS Feeds and marks it read.
- Wednesday 9 December, 2:15 to 2:37 a.m. [08:15 to 08:37 UTC]: the same IP returned on the old session, with no new prompt, and read mail. Our logs show no revoked session and no removed rule.

## What we've done
We reviewed the sign-in, mailbox and workstation logs. That IP appears only on Jordan's account, and the workstation logs show no sign of compromise. These fixes have to be made in Harbor Lane's Microsoft 365, so they're steps for your team.

## What you need to do
1. **Now:** Block Jordan's sign-in, reset the password, then run `Revoke-MgUserSignInSession -UserId jordan.reyes@harborlane.example.com` (`revoke-sessions-and-reset-password.md`). A password reset alone leaves the attacker's session working. Review Jordan's authentication methods before unblocking (`review-mfa-methods.md`). Give the temporary password by phone, not email.
2. **Now, at the same time:** Ask Priya's team to list every payment made or scheduled since Tuesday 7:03 a.m. Central, including the two paid invoices. Confirm each with the vendor by phone on a number from their own records, and call the bank at once about any account the vendor doesn't recognize (`prevent-payment-fraud-after-bec.md`).
3. **Now, after step 1:** Save the output of `Get-InboxRule -Mailbox jordan.reyes@harborlane.example.com -IncludeHidden | Format-List Name,Description,Enabled,ForwardTo,MoveToFolder,MarkAsRead,SubjectOrBodyContainsWords`. Then remove `..` and check the mailbox's own forwarding settings (`remove-malicious-inbox-rule.md`). Removing it earlier lets the attacker recreate it.
4. **Today:** Run a message trace for mail to `jr.ap.archive@mailstore.example.com`. Ask Jordan what else the caller asked for, such as installing software, and have them check the RSS Feeds folder. Warn staff never to read out codes (`recognize-fake-help-desk-calls.md`).

## What happens next
We'll send the next update by 11:04 a.m. Central on Wednesday [17:04 UTC]. A call is required, and we'd like to take you up on your offer this morning to go through steps 1 to 3. We can't yet say whether any mail was forwarded or any payment is affected.

SOC Support
