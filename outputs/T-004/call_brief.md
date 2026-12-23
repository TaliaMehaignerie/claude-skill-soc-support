# Call-prep brief: T-004

**Call:** Sean Gallagher, Help desk lead, Ironwood Tech Services  ·  **Severity:** Critical  ·  **Call is:** required (SOC Support leads; Tactical Response owns the investigation)

## Purpose
Get the stolen session ended and a payment check started now, because the attacker's session may still work and the attacker searched for `wire`, `bank details` and `ACH`.

## The one thing they must agree to
Revoke Alyssa Moreno's sessions and reset the password in Entra (in that order, together) now, with a named person doing it and a time they will be done, while Brightwater starts the payment check at the same time.

## Three key facts
1. On Thursday 10 Dec at 8:41 a.m. Mountain (15:41Z), `nvhelper.exe` on `BWP-LT-07` zipped the Edge `Cookies` and `Login Data` files and then connected to `203.0.113.120`, a hosting provider.
2. On Tuesday 15 Dec from 2:12 to 2:44 a.m. Mountain (09:12 to 09:44Z), the same session ID from Alyssa's Thursday MFA sign-in was used from `203.0.113.150` with no MFA prompt: 38 files downloaded, including `Owner Payout Bank Details.xlsx`, and mail searched for `wire`, `bank details`, `ACH`.
3. Nothing we have seen shows the session has been ended. Last attacker activity in the logs is 09:44:33Z.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Are the malware alert and this sign-in connected? | Yes. The session ID in the Tuesday sign-ins matches Alyssa's Thursday MFA sign-in, three minutes before the malware ran. |
| Her password is strong and she has MFA. How did they get in? | They didn't need either. The stolen browser cookie is a signed-in session. Whether saved passwords were also taken is unknown; `Login Data` was copied. |
| The scan was clean. Why isn't that enough? | A scan stops the malware running again; it doesn't undo what was copied (`respond-to-infostealer.md`). |
| Could it have been Alyssa at home? | You told us Alyssa says they were asleep. `203.0.113.150` is a residential address in Aurora, new to the tenant, and not one we have seen Alyssa sign in from. Residential doesn't mean Alyssa. |
| Was money taken? What data left? | Unknown. The logs show 38 downloads and 17 mail items accessed, not what was done afterward. Brightwater has to check payment and bank-detail requests. |
| Is it just Alyssa? | In the logs we reviewed, no other user signed in from `203.0.113.150`, and `203.0.113.120` appears only on `BWP-LT-07`. Other computers have not been reviewed in full. |
| Did the attacker add a way back in (inbox rule, MFA method)? | We found no inbox-rule or mailbox-setting events in the audit log. MFA changes need an Entra audit-log check, which is a step for them. |
| What will Tactical Response do? | We are sending them the timeline. We can't say what they will do or when yet. |

## Remediation steps to walk through
1. Revoke sessions, then reset the password; optionally block sign-in first; hand over the new password by phone or in person (`revoke-sessions-and-reset-password.md`). `Revoke-MgUserSignInSession -UserId alyssa.moreno@brightwaterpm.example.com`.
2. At the same time, Brightwater checks payments and owner bank-detail changes since 2:12 a.m. Tuesday by calling a known number. Not in the KB: analyst to confirm.
3. Review MFA methods and Entra audit events for **User registered security info** since Thursday (`review-mfa-methods.md`).
4. Change every password saved in Edge on `BWP-LT-07` (`respond-to-infostealer.md`, step 5).
5. Rebuild `BWP-LT-07` or follow Tactical Response's advice (`respond-to-infostealer.md`, step 6).
6. Review which sensitive data may have left, and tell Brightwater (`respond-to-infostealer.md`, step 7).

## Suggestions for the partner (optional)
- Worth considering: Conditional Access that requires a compliant device or token protection. This incident shows a stolen cookie worked from another network with no prompt (`respond-to-infostealer.md`).
- Worth considering: phishing-resistant MFA for accounts that handle money or administration, once the highest-risk accounts are identified (`review-mfa-methods.md`).
- Worth considering: a way to catch software installs like `PDFPro_Setup_2026.exe` run from Downloads. Not in the KB: analyst to confirm.

## Don't say
- That no data was taken or that no money moved. The logs don't show either way.
- That the password was stolen or that Alyssa was phished. Unknown.
- That the laptop is clean, or that the attacker is gone.
- What Tactical Response will do, or when this will be resolved.
- Anything implying the partner closed the earlier ticket wrongly.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported (for example, Alyssa's account of the night).
- Whether Alyssa's role involves payments (not known to us).
- When the next update is due: 2026-12-15T17:30:00Z.
