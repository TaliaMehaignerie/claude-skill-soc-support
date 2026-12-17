# Call-prep brief: T-001

**Call:** Ryan Castillo, service desk technician, Bluegate IT Services (Harbor Lane Accounting)  ·  **Severity:** Critical  ·  **Call is:** required

## Purpose
Get Jordan Reyes's sessions revoked and the payment check started, because the attacker was still in the account at 2:37 a.m. Central on Wednesday and Ryan has offered a call this morning.

## The one thing they must agree to
Revoke Jordan's sessions and reset the password now, while we are on the call or within the hour, before removing the rule. Our next check is 11:04 a.m. Central (17:04 UTC). In parallel, Priya's team starts listing payments since Tuesday 7:03 a.m. Central.

## Three key facts
1. Tuesday 8 December, 6:41 to 6:58 a.m. Central: 11 unapproved sign-in prompts from `203.0.113.45` (a hosting provider). At 7:03 a.m. one was approved. At 7:11 a.m. the attacker created the inbox rule `..` (forwards invoice, payment, remittance, wire, ACH and bank-details mail to `jr.ap.archive@mailstore.example.com`, moves it to RSS Feeds, marks it read).
2. Wednesday 9 December, 2:15 to 2:37 a.m. Central: the same IP came back on the old session with no new prompt and read mail. Our logs show no revoked session and no removed rule.
3. The workstation logs show no sign of compromise, and `203.0.113.45` appears only on Jordan's account in our logs. Ryan says Jordan read a number out to a caller. That is partner-reported.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Is the attacker still in? | Treat them as in. They were at 2:37 a.m. Central Wednesday, on a session that is still valid until sessions are revoked. A password reset alone won't end it. |
| Do we need to worry about the vendor payments? | Yes, check them. The rule forwards any matching mail and hides it, and the attacker read Jordan's mail. We can't say whether any mail was forwarded or whether either paid invoice is affected. A message trace and vendor calls will show it. |
| What do we do first? | Block sign-in, reset the password, revoke sessions, review MFA methods. Then remove the rule. Finance check at the same time. |
| Was the caller the attacker? | Very likely. 11 prompts, then an approval, fits a number being read out. We can't confirm the call from the logs. Ask what else the caller asked for, such as installing software or remote access. |
| How did they get the password? | Unknown. Prompts only start after a correct password. Jordan's account of any phishing or reuse may help. |
| Was Jordan's workstation hit? | The Windows logs we have show no sign of it. Remote-access software would change that, so ask. |
| Is Jordan in trouble? | No. These calls are built to convince. Praise reporting it. |
| Can we get money back if a payment was bad? | We can't promise that. It depends on the bank and how fast they act. Tell them to call the bank the same day. |

## Remediation steps to walk through
1. Block sign-in, reset the password, revoke sessions, review MFA methods, then unblock and give the temporary password by phone (`revoke-sessions-and-reset-password.md`, `review-mfa-methods.md`).
2. Finance check: list payments since Tuesday 7:03 a.m. Central, confirm each by phone on a known number, call the bank about any unrecognized account (`prevent-payment-fraud-after-bec.md`).
3. Save the rule details, remove `..`, check mailbox forwarding settings, run a message trace for `jr.ap.archive@mailstore.example.com` (`remove-malicious-inbox-rule.md`).
4. Ask Jordan what else the caller asked for, warn staff, and agree a call-back check (`recognize-fake-help-desk-calls.md`).

## Suggestions for the partner (optional)
- Worth considering: number matching and additional context for Authenticator, if not already on. The attacker passed MFA by getting the user to approve a prompt.
- Worth considering: passkeys or another method that can't be read out, starting with staff who handle payments. This attack worked through a phone call.
- Worth considering: two people approving unusual payments and a phone check on any bank-detail change for the next few weeks, because the attacker has seen payment mail.
- Worth considering: telling key vendors the mailbox was compromised, so they treat odd requests with care.

## Don't say
- That no data was taken or no mail was forwarded. We haven't seen the message trace.
- That either paid invoice is fraudulent or safe.
- That money can be recovered, or when this will be resolved.
- That Jordan handles payments. Nothing in the ticket or logs says so.
- That the caller was definitely the attacker. It is likely, not confirmed.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (for example, what the caller asked Jordan for).
- Whether sessions were revoked, and at what time.
- When the next update is due: 2026-12-09T17:04:00Z.
