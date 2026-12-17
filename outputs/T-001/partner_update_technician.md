**Subject:** Harbor Lane Accounting: attacker likely still in Jordan Reyes's mailbox, revoke sessions and check payments now

Hi Ryan,

Assume the attacker is still in Jordan's account, and yes, Priya should check the two invoices paid this week. Both steps below start now. We'd like to take you up on the call.

## What happened
- Tuesday 8 December, 6:41 to 7:03 a.m. Central (12:41 to 13:03 UTC): 11 MFA prompts to Jordan from `203.0.113.45`, a hosting provider new to Harbor Lane, then a successful sign-in. You told us Jordan read a number to a fake help-desk caller; the timing fits, but the logs can't confirm the link.
- 7:11 a.m. (13:11 UTC): that address created inbox rule `..`. It forwards mail containing invoice, payment, remittance, wire, ACH or bank details to `jr.ap.archive@mailstore.example.com`, moves it to RSS Feeds and marks it read. The logs don't show whether any mail was actually forwarded.
- Wednesday 9 December, 2:15 a.m. (08:15 UTC): the same address signed in again without a new MFA prompt and read mail until 2:37 a.m. (08:37 UTC). Nothing we have shows that session ended.

## What we've done
These fixes are in Harbor Lane's Microsoft 365, so they're steps for your team. In the logs we have, `203.0.113.45` appears only on Jordan's account, and Jordan's computer `HLA-WS-04` shows only ordinary activity.

## What you need to do
1. **Now:** End the attacker's access in this order (`revoke-sessions-and-reset-password.md`, then `remove-malicious-inbox-rule.md`): block sign-in, reset Jordan's password, run `Revoke-MgUserSignInSession -UserId jordan.reyes@harborlane.example.com`, then remove rule `..`. Revoke first, or a signed-in attacker can recreate the rule.
2. **Now, at the same time:** Have Priya's team list every payment made or scheduled since Tuesday 7:03 a.m. Central and confirm each with the vendor by phone, using a number from their own records (`prevent-payment-fraud-after-bec.md`). If any went to an account the vendor doesn't recognise, call the bank today.
3. **Today:** Review Jordan's MFA methods (`review-mfa-methods.md`), check mailbox-level forwarding, run a message trace for `jr.ap.archive@mailstore.example.com`, check the RSS Feeds folder, and check other mailboxes, finance first.
4. **Today:** Ask Jordan what else the caller asked for, and warn staff (`recognize-fake-help-desk-calls.md`).
5. **This week:** Move finance accounts to passkeys.

## What happens next
Our next update will come by 11:04 a.m. Central (17:04 UTC). We'll call you this morning to walk through steps 1 and 2. We don't yet know how the attacker got Jordan's password.

SOC Support
