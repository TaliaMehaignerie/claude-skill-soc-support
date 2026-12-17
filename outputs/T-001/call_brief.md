# Call-prep brief: T-001

**Call:** Ryan Castillo, service desk technician, Bluegate IT Services  ·  **Severity:** Critical  ·  **Call is:** required

## Purpose
Get Jordan Reyes's account locked down and the two paid invoices checked now, because the attacker was still reading mail at 2:37 a.m. Central on Wednesday, 9 December [2026-12-09T08:37:58Z] and nothing in the logs shows they have been removed.

## The one thing they must agree to
Block sign-in, reset the password and revoke sessions for `jordan.reyes@harborlane.example.com` before anything else, during the call or straight after it. Priya's team phones the vendors about the two paid invoices at the same time.

## Three key facts
1. At 7:03 a.m. Central on Tuesday, 8 December [2026-12-08T13:03:52Z] the attacker signed in from `203.0.113.45` (hosting provider) after 11 failed MFA prompts. At 7:11 a.m. Central [13:11:26Z] they created inbox rule `..`, which forwards payment-related mail to `jr.ap.archive@mailstore.example.com`.
2. The attacker came back at 2:15 a.m. Central on Wednesday, 9 December [2026-12-09T08:15:33Z] on an existing session, with no new MFA prompt, and read mail until 2:37 a.m. [08:37:58Z]. Resetting the password alone would not stop that.
3. The logs we have show no other user signing in from that IP and no sign of compromise on Jordan's workstation `HLA-WS-04`. That is a partial check.

## Likely questions
| They may ask | Answer |
| --- | --- |
| What do we do first? | Block sign-in, reset the password and revoke sessions (`revoke-sessions-and-reset-password.md`). Then remove rule `..` (`remove-malicious-inbox-rule.md`). Removing the rule first lets the attacker recreate it. |
| Is the attacker still in the account? | Unknown. The last attacker-IP event we have is 2026-12-09T08:37:58Z. Nothing in the logs shows sessions revoked or the rule removed, so treat it as yes. |
| Do we need to worry about the vendor payments? | Yes, check both. The rule forwards any matching mail and the attacker read mail. We don't know what was forwarded or read. The exposure window starts at 7:03 a.m. Central on 8 December. Have finance phone each vendor on a known number (`prevent-payment-fraud-after-bec.md`). |
| The caller said they were our help desk. Was that you? | We can't verify the call. Ryan says it wasn't Bluegate. The timing fits the approval at 7:03 a.m. Central. Treat the account as compromised (`recognize-fake-help-desk-calls.md`). |
| How did they get the password? | Unknown. The logs begin at the MFA stage. We can look at Entra sign-in history before 8 December. |
| What was forwarded? | Unknown. A message trace for `jr.ap.archive@mailstore.example.com` in the Exchange admin center will show it. |
| Can the money be recovered? | We can't promise that. If a payment went to an unrecognized account, call the bank today. |

## Remediation steps to walk through
1. Block sign-in, reset the password and revoke sessions (`revoke-sessions-and-reset-password.md`).
2. Finance phones the vendors for both paid invoices on known numbers (`prevent-payment-fraud-after-bec.md`).
3. Save the `Get-InboxRule` output, then remove rule `..` and re-check (`remove-malicious-inbox-rule.md`).
4. Check the mailbox's own forwarding fields and run a message trace (`remove-malicious-inbox-rule.md`).
5. Review Jordan's MFA methods before unblocking (`review-mfa-methods.md`).
6. Warn staff about fake help-desk calls (`recognize-fake-help-desk-calls.md`).
7. Ask what else the caller asked for, in particular any software install or remote access.

## Don't say
- That no data was taken, or that nothing was forwarded. The logs don't show either.
- That the money can be recovered, or when the incident will be resolved.
- That the attacker is gone. We don't know.
- Anything that blames Bluegate for the delay, or blames Jordan for reading out the number.
- That the rule has been sending mail. The logs show the rule exists, not that any message was forwarded.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (especially what Jordan says about the call).
- Whether the two invoices were verified, and the result.
- When the next update is due: 11:04 a.m. Central on Wednesday, 9 December [2026-12-09T17:04:00Z].
