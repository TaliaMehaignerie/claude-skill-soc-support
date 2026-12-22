# Call-prep brief: T-001

**Call:** Ryan Castillo, service desk technician, Bluegate IT Services  ·  **Severity:** Critical  ·  **Call is:** required

## Purpose
Ryan offered a call this morning, and a Critical business email compromise needs one: the attacker was last seen in Jordan's mailbox at 2026-12-09T08:37:58Z and nothing in the logs shows they have been removed.

## The one thing they must agree to
Block Jordan's sign-in, reset the password and revoke all sessions in Entra now, while Priya starts the payment check at the same time. Then remove rule `..`. Revoke before removing the rule, or the attacker can recreate it.

## Three key facts
1. Tuesday 8 December, 7:03 a.m. Central [13:03:52 UTC]: an MFA prompt was approved after 11 earlier prompts from `203.0.113.45`, a hosting provider. Ryan says Jordan read a number out to a caller posing as Bluegate's help desk (partner-reported).
2. 7:11 a.m. Central [13:11:26 UTC]: rule `..` was created, set to forward mail mentioning invoice, payment, remittance, wire, ACH or bank details to `jr.ap.archive@mailstore.example.com`.
3. Wednesday 9 December, 2:15 a.m. Central [08:15:33 UTC]: the attacker came back on an existing session with no MFA prompt, and read mail until 2:37 a.m. [08:37:58 UTC].

## Likely questions
| They may ask | Answer |
| --- | --- |
| Is the attacker still in? | As far as the logs show, yes. The last activity we have is 08:37:58 UTC, and nothing shows the session ended. Revoking sessions is what ends it. |
| Do we need to worry about the two invoices Priya paid? | Yes, check them. The attacker read mail from 7:08 a.m. Tuesday and the rule is set to forward payment mail. We can't say whether any invoice was affected. Check every payment since 7:03 a.m. Tuesday by phoning each vendor on a known number. |
| Was money stolen / was data taken? | We don't know. The logs show mail was read (about 150 items by count) and that the rule exists. They don't show whether mail was forwarded. A message trace for `jr.ap.archive@mailstore.example.com` will. |
| Was the call connected to this? | The approval came 4m 53s after the last denied prompt, which fits the call. The logs can't show the call. Treat it as the attacker. Ask for the caller's number, the time, and whether Jordan was asked to install anything. |
| How did they get the password? | Unknown. The prompts only began after a correct password. Nothing in these logs shows how. |
| Is Jordan's computer affected? | The Windows logs we have show only ordinary programs on `HLA-WS-04`. That is not proof the computer is clean. |
| Is anyone else affected? | `203.0.113.45` appears only on Jordan's account in the logs reviewed. Other mailboxes have not been checked; ask them to check for new rules, finance first. |
| Did the attacker add an MFA method? | Unknown. Our log sources carry no registration events. They need to check **Authentication methods** in Entra. |
| Why didn't resetting the password stop it? | The attacker used a saved session. A reset alone leaves it working, so sessions must be revoked as well. |

## Remediation steps to walk through
1. Block sign-in, reset password, revoke sessions: `revoke-sessions-and-reset-password.md`.
2. Payment check by phone, bank if needed, hold on bank-detail changes: `prevent-payment-fraud-after-bec.md`.
3. Save the rule's details, remove rule `..`, confirm: `remove-malicious-inbox-rule.md`.
4. Check mailbox forwarding settings and run a message trace to `jr.ap.archive@mailstore.example.com`: `remove-malicious-inbox-rule.md`.
5. Review and delete unknown MFA methods: `review-mfa-methods.md`.
6. Get call details from Jordan; warn staff: `recognize-fake-help-desk-calls.md`.
7. Check other mailboxes for new rules.

## Suggestions for the partner (optional)
- Worth considering a phishing-resistant method (passkey or security key) for anyone who handles payments, because here the approval was obtained by a phone call and a number read aloud (`review-mfa-methods.md`).
- Worth considering turning on number matching with additional context in Microsoft Authenticator, so the prompt shows where the sign-in comes from (same article). We don't know the current setting.
- Worth agreeing a call-back routine so staff can check any "help desk" call (`recognize-fake-help-desk-calls.md`), and two-person approval for unusual payments for a few weeks (`prevent-payment-fraud-after-bec.md`).
- Worth considering how reports reach someone quickly, since the SOC report sat in a shared inbox overnight. Word this as an offer, not a criticism.

## Don't say
- That no data was taken, or that mail was or wasn't forwarded: the logs don't show it either way.
- That the invoices paid this week were or weren't affected.
- That Jordan's computer is clean, or that no other mailbox is affected: neither has been fully checked.
- That the attacker is gone before the sessions are revoked and sign-ins stop.
- Any time by which this will be resolved.
- Anything that blames Jordan or Bluegate.

## Record afterward
- What they agreed to, and who does each step by when (especially the revoke and the payment check).
- Anything new they told us, marked as partner-reported (caller's number and time, Jordan's role, results of the payment check and message trace).
- Next update due by 2026-12-09T17:04:00Z.
