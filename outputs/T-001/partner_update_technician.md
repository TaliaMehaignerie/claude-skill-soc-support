**Subject:** URGENT: Jordan Reyes's account is compromised and the attacker came back on 9 Dec. Lock it down now.

Hi Ryan,

Thanks for the detail. Start with the account lockdown below and have Priya's team check the two paid invoices at the same time.

## What happened
You asked **is the attacker still in the account?** We can't confirm either way, so please treat it as yes. The attacker was still using Jordan's session after our report. The logs we have show the attacker IP `203.0.113.45` (a hosting provider, Northvale Cloud Hosting) signing in again at 2:15 a.m. Central on Wednesday, 9 December [2026-12-09T08:15:33Z]. It did not need a new MFA approval because it reused an existing session. It then read mail until 2:37 a.m. Central [2026-12-09T08:37:58Z]. The logs we have show nothing after that, but nothing in them shows the sessions being revoked or the rule being removed.

How it started:
- From 6:41 a.m. to 6:58 a.m. Central on Tuesday, 8 December [12:41:07Z to 12:58:46Z], there were 11 failed MFA prompts for `jordan.reyes@harborlane.example.com` from `203.0.113.45`.
- At 7:03 a.m. Central [2026-12-08T13:03:52Z] a prompt was approved and the attacker signed in.
- At 7:11 a.m. Central [2026-12-08T13:11:26Z] the attacker created an inbox rule named `..`. It matches mail containing `invoice;payment;remittance;wire;ACH;bank details`. It forwards that mail to `jr.ap.archive@mailstore.example.com`, moves it to `RSS Feeds` and marks it read.

About the call: **you told us** someone claiming to be your help desk phoned Jordan after the prompts and Jordan read out "the number on the screen". That wasn't us. The logs don't show the call itself, but the timing fits the approval at 7:03 a.m. Central. Treat Jordan's account as fully compromised, and don't blame Jordan.

**Vendor payments.** Yes, Priya should check them. The forwarding rule forwards any matching mail, and the attacker read mail from the account. The logs we have don't show what was forwarded or which messages were read. The exposure window starts at 7:03 a.m. Central on Tuesday, 8 December and runs until sessions are revoked.

## What we've done
We reviewed the sign-in, mail audit and workstation logs for Jordan's account. SOC Support has taken no action in the client's tenant, because the fixes have to be made there. The logs we have show no other user signing in from `203.0.113.45` and no sign of compromise on Jordan's workstation `HLA-WS-04`. That is a partial check, not a clean bill of health.

## What you need to do
1. **Now: lock the account** (`revoke-sessions-and-reset-password.md`). Do these first. If you remove the rule while the attacker is still signed in, they can recreate it.
   - In the Entra admin center, block sign-in for Jordan (**Account enabled** off). This stops the attacker signing back in between steps.
   - Reset the password to a temporary one with change at next sign-in. If the account is synced from on-premises AD, reset it there.
   - Select **Revoke sessions**, or run `Revoke-MgUserSignInSession -UserId jordan.reyes@harborlane.example.com`. This ends the stolen session. A password reset alone would not.
2. **Now, in parallel: check the two paid invoices** (`prevent-payment-fraud-after-bec.md`). Ask Priya's team to list every payment made or scheduled since 7:03 a.m. Central on Tuesday, 8 December. Confirm each one with the vendor by phone, using a number from their own records and never one from a recent email, and check the bank details are the vendor's real ones. If any went to an account the vendor doesn't recognize, call the client's bank right away and report it to the FBI's IC3. Don't promise Priya the money can be recovered.
3. **Now: remove the rule** (`remove-malicious-inbox-rule.md`), once sessions are revoked. Run `Get-InboxRule -Mailbox jordan.reyes@harborlane.example.com -IncludeHidden | Format-List Name,Description,Enabled,ForwardTo,ForwardAsAttachmentTo,RedirectTo,MoveToFolder,MarkAsRead,DeleteMessage,SubjectOrBodyContainsWords` and save the output. Then run `Remove-InboxRule -Mailbox jordan.reyes@harborlane.example.com -Identity ".."` and re-run the first command to confirm it's gone.
4. **Today: check the mailbox's own forwarding** with `Get-Mailbox -Identity jordan.reyes@harborlane.example.com | Format-List ForwardingSmtpAddress,ForwardingAddress,DeliverToMailboxAndForward`. Both forwarding fields should be empty.
5. **Today: run a message trace** in the Exchange admin center for mail sent to `jr.ap.archive@mailstore.example.com`. This is the only way to see what left. Also have Jordan look in `RSS Feeds` for vendor replies or payment questions they never saw.
6. **Today: review Jordan's MFA methods** (`review-mfa-methods.md`) before unblocking. Check **Authentication methods** and **User registered security info** events, and delete anything Jordan doesn't recognize. Confirm number matching and additional context are on for Microsoft Authenticator.
7. **Today: warn all staff** (`recognize-fake-help-desk-calls.md`) that IT will never ask for a sign-in code, the on-screen number or a password. Ask Jordan what else the caller asked for, such as installing software, and whether anyone else got a call. Tell us the answers, because installed software would change our route.
8. **Today: check other mailboxes**, especially finance, for the same rule, and watch Jordan's sign-in logs over the next day for `203.0.113.45`. Hand the temporary password to Jordan by phone or in person, never by email.
9. **This week:** hold any change to vendor bank details until it is confirmed by phone, and ask for two approvers on unusual payments. Move finance accounts to a phishing-resistant method such as a passkey, because a prompt can be talked out of a user but a passkey can't. Consider telling key vendors the mailbox was compromised.

Still unknown: how the attacker got Jordan's password, what was forwarded, and which messages were read.

## What happens next
This is Critical, so our next update will come by 11:04 a.m. Central on Wednesday, 9 December [2026-12-09T17:04:00Z]. A call is required, and we'd like to take you up on your offer this morning. In it we'd walk through steps 1 to 3, agree who does each one and by when, and ask Jordan about the call. Please tell us as soon as step 1 is done. After that we'll check the sign-in logs for further activity from `203.0.113.45`.

SOC Support
