# Call-prep brief: T-001

**Call:** Ryan Castillo, Service desk technician, Bluegate IT Services  ·  **Severity:** Critical  ·  **Call is:** required

## Purpose
Get Jordan Reyes's account locked and the forwarding rule removed now, and start the check of vendor payments, because the attacker returned at 2:15 a.m. Central on Wednesday and the rule is still sending payment mail out.

## The one thing they must agree to
During this call, Bluegate blocks Jordan's sign-in, resets the password and revokes sessions in Entra, then removes the rule "..". Sessions must go first so the attacker can't recreate it. Ask for a confirmation to the ticket as soon as it's done.

## Three key facts
1. At 7:03 a.m. Central on Tuesday, 8 December [2026-12-08T13:03:52Z], an MFA prompt was approved after 11 failed prompts from 203.0.113.45, a hosting provider. At 7:11 a.m. [13:11:26Z] the rule ".." was created, forwarding payment-related mail to jr.ap.archive@mailstore.example.com and hiding it in RSS Feeds.
2. The attacker signed in again at 2:15 a.m. Central on Wednesday, 9 December [2026-12-09T08:15:33Z] with no MFA prompt, and read mail until 2:37 a.m. [08:37:58Z]. Nothing in the logs shows their access has been cut off.
3. Ryan reported that a caller posing as Bluegate's help desk got Jordan to read out "the number on the screen", and that two invoices were paid this week (both partner-reported). The logs we have show no other user from 203.0.113.45 and no sign of compromise on HLA-WS-04.

## Likely questions
| They may ask | Answer |
| --- | --- |
| What do we do first? | Block sign-in, reset the password, revoke sessions (KB: revoke-sessions-and-reset-password). Then review MFA methods, then remove the rule. |
| Is the attacker still in? | Assume yes. They returned after the SOC report. Their last activity in the logs is 2:37 a.m. Central Wednesday, but nothing shows the session ended. |
| Do we need to worry about the two invoices? | Yes, check them. The rule has hidden payment mail since 7:11 a.m. Tuesday. We can't tell from the logs whether those invoices were affected. Finance should confirm each by phone with the vendor, on a known number. |
| Was it really not us on the phone? | You told us it wasn't. We can't see the call. The timing fits it: approval came about five minutes after the last failed prompt. |
| What did the attacker take? | Unknown. The logs show mail being accessed, not which messages. A message trace for jr.ap.archive@mailstore.example.com shows what was forwarded. |
| Was anything else hit? | The logs we have show no other user from that IP, no similar rule on other mailboxes, and no sign of compromise on HLA-WS-04. Check other mailboxes anyway, finance first. |
| How did they get the password? | Unknown. MFA prompts normally follow a correct password, so they likely had it. Phishing mail or reuse are possible, and nothing in the logs says which. |
| When will this be fixed? | We can't give a resolution time. Our next update will be by 11:04 a.m. Central. |

## Remediation steps to walk through
1. Block sign-in, reset password (temporary, change at next sign-in), revoke sessions. Give Jordan the password by phone (KB: revoke-sessions-and-reset-password).
2. Review MFA methods and Entra audit logs for "User registered security info" before unblocking (KB: review-mfa-methods).
3. `Get-InboxRule ... -IncludeHidden`, save the output, `Remove-InboxRule`, re-check, then check mailbox forwarding (KB: remove-malicious-inbox-rule).
4. Finance: hold bank-detail changes, list payments since 7:03 a.m. Tuesday, phone vendors, call the bank about any unrecognised account (KB: prevent-payment-fraud-after-bec).
5. Message trace to jr.ap.archive@mailstore.example.com. Ask Jordan what else the caller wanted; send the staff warning (KB: recognize-fake-help-desk-calls).

## Don't say
- That no data was taken, or that nothing was forwarded. The logs don't show it either way.
- That the invoices were or were not affected.
- When this will be resolved, or that money can be recovered.
- That the attacker is definitely gone after the steps. We'll check the logs once they're done.
- That the call came from the attacker as a fact. It is partner-reported and fits the timing.
- Anything that blames Jordan or Bluegate.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (for example, what else the caller asked for, which invoices were paid and to whom).
- When the next update is due: 2026-12-09T17:04:00Z.
