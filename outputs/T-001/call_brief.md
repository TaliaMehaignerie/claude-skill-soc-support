# Call-prep brief: T-001

**Call:** Ryan Castillo, service desk technician, Bluegate IT Services  ·  **Severity:** Critical  ·  **Call is:** required

## Purpose
Get Jordan Reyes's account locked and the payment check started now, because the attacker came back on Wednesday and the forwarding rule may still be in place.

## The one thing they must agree to
Block Jordan's sign-in, reset the password and revoke sessions before anything else, while Priya's team starts the payment check at the same time. Both start on this call.

## Three key facts
1. The attacker signed in at 7:03 a.m. Central on Tuesday 8 December, created rule `..` at 7:11 a.m., and came back at 2:15 a.m. Wednesday 9 December, reading mail until 2:37 a.m. (log:entra_signins, log:m365_audit).
2. The rule forwards payment-related mail to `jr.ap.archive@mailstore.example.com`, moves it to RSS Feeds and marks it read. The logs don't show whether any mail was actually forwarded.
3. The logs we have show `203.0.113.45` (hosting provider) only on Jordan's account, and `HLA-WS-04` shows only ordinary activity.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Is the attacker still in? | Assume yes. The last activity we saw was 2:37 a.m. Wednesday, but nothing shows the session ended. The Wednesday sign-in needed no new MFA prompt. |
| Did the fake help-desk call cause this? | You told us the call happened. The approval at 7:03 a.m. Tuesday fits the timing, but the call's time isn't in the logs. Treat the account as compromised (`recognize-fake-help-desk-calls.md`). |
| Did the two invoices go to the attacker? | We don't know. The logs show the rule and the attacker reading mail, not what was forwarded or which payments were affected. Priya's team must confirm each payment by phone. A message trace for the forwarding address will show what left. |
| How did they get the password? | Unknown. Ask Jordan about phishing mail or reused passwords. The logs we have don't show it. |
| Can the money be recovered? | We can't promise that. If a payment went to an account the vendor doesn't recognise, call the bank today; recovery depends on the bank. |
| Is it only Jordan? | The logs we have show only Jordan, but attackers often hit more than one account. Check other mailboxes, finance first. |
| Does Jordan's computer need rebuilding? | The logs we have show no sign of compromise on `HLA-WS-04`. We'd route differently if that changed. |
| When will this be resolved? | We can't give a time. Our next update is due by 11:04 a.m. Central. |

## Remediation steps to walk through
1. Block sign-in, reset password (temporary, change at next sign-in), run `Revoke-MgUserSignInSession -UserId jordan.reyes@harborlane.example.com`; give the new password by phone (`revoke-sessions-and-reset-password.md`).
2. Remove rule `..` after sessions are revoked: save the `Get-InboxRule -IncludeHidden` output first, then `Remove-InboxRule`, then re-check (`remove-malicious-inbox-rule.md`).
3. Payment check: list payments since Tuesday 7:03 a.m. Central, confirm each by phone on a known number, call the bank today about any unrecognised account, hold bank-detail changes, consider IC3 reporting (`prevent-payment-fraud-after-bec.md`).
4. Review MFA methods, delete unknown ones, and turn on number matching with additional context (`review-mfa-methods.md`).
5. Check mailbox forwarding fields, run the message trace for `jr.ap.archive@mailstore.example.com`, and look in the RSS Feeds folder (`remove-malicious-inbox-rule.md`).
6. Ask Jordan what else the caller asked for; warn staff (`recognize-fake-help-desk-calls.md`).

## Don't say
- That no data or mail was taken, or that the forwarding rule did or did not send mail.
- That the invoices Priya paid were or were not affected.
- That the money can be recovered, or when this will be resolved.
- That the fake caller and the attacker are definitely the same, beyond "the timing fits".
- Anything that blames Jordan or Bluegate for the delay.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (for example, payment details, what else the caller asked for).
- Whether sessions were revoked and rule `..` removed, and the times.
- When the next update is due.
