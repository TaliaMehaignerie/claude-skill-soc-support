**Subject:** Harbor Lane Accounting: attacker still active in Jordan's mailbox, action needed now

Hi Ryan,

Yes, assume the attacker is still in Jordan's account, and yes, Priya should check vendor payments. Start steps 1 and 2 now, together. Yes to a call this morning: reply with the best number and we'll ring you.

## What happened
- Tuesday 8 December, 6:41 to 6:58 a.m. Central [12:41 to 12:58 UTC]: 11 MFA prompts for `jordan.reyes@harborlane.example.com` from `203.0.113.45`, a hosting-provider server, went unanswered or were declined. One was approved at 7:03 a.m. [13:03:52 UTC]. You told us Jordan read a number to a fake help-desk caller; the timing fits, though our logs can't show the call.
- 7:11 a.m. [13:11:26 UTC]: the same IP created inbox rule `..`. It forwards any mail mentioning invoice, payment, remittance, wire, ACH or bank details to `jr.ap.archive@mailstore.example.com`, files it in `RSS Feeds` and marks it read. Our logs don't show whether any mail was forwarded.
- Wednesday 9 December, 2:15 a.m. [08:15:33 UTC]: `203.0.113.45` returned with no new MFA prompt, on an existing session, and read mail until 2:37 a.m. [08:37:58 UTC]. Nothing shows that session ended or the rule removed.

## What we've done
We reviewed the sign-in, audit and Windows logs. The fixes have to be made in Harbor Lane's Microsoft 365, so they're steps for your team. In what we reviewed, only Jordan's account was touched and `HLA-WS-04` shows only ordinary programs.

## What you need to do
1. **Now:** In Entra, block Jordan's sign-in, reset the password and revoke sessions (`revoke-sessions-and-reset-password.md`): `Revoke-MgUserSignInSession -UserId jordan.reyes@harborlane.example.com`. A reset alone won't end the saved session the attacker returned on. Give Jordan the new password by phone.
2. **Now, at the same time:** Priya lists every payment made or scheduled since 7:03 a.m. Tuesday and confirms each by phone, on a number from their own records. If any went to an unfamiliar account, call the bank immediately (`prevent-payment-fraud-after-bec.md`).
3. **Now, after step 1:** Save the `Get-InboxRule -IncludeHidden` output, then run `Remove-InboxRule -Mailbox jordan.reyes@harborlane.example.com -Identity ".."` and re-check (`remove-malicious-inbox-rule.md`).
4. **Today:**
   - Check mailbox forwarding settings, and run a message trace for mail to `jr.ap.archive@mailstore.example.com`.
   - Have Jordan check `RSS Feeds` for vendor mail they never saw.
   - Delete unknown methods under **Authentication methods** (`review-mfa-methods.md`).
   - Get the caller's number and time from Jordan, and warn staff (`recognize-fake-help-desk-calls.md`).
   - Check other mailboxes for new rules, finance first.

## What happens next
We'll keep checking for sign-ins from `203.0.113.45` and send the next update by 11:04 a.m. Central on Wednesday 9 December [17:04 UTC]. On the call we'll go through steps 1 to 4 and agree who does each.

SOC Support
