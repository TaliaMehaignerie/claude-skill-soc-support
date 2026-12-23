**Subject:** Brightwater Property Management: Alyssa Moreno's 2 a.m. sign-in was a stolen session, action needed now

Hi Sean,

The 2 a.m. sign-in was not Alyssa, and it's connected to last Thursday's malware. We're treating this as an active compromise.

Your questions:
- Connected? Yes. On Thursday, `nvhelper.exe` zipped the Edge `Cookies` and `Login Data` files on `BWP-LT-07`, then connected to `203.0.113.120`, a hosting provider. Quarantine and a clean scan don't undo a copy already made.
- How, with a strong password and MFA? The attacker needed neither. The Tuesday sign-in reused the session from Alyssa's own MFA sign-in on Thursday (session ID `cd5c7b51-96d6-4fff-93a9-7367d32b0fb2`), so no prompt appeared.
- Was it Alyssa at home? You told us Alyssa says they were asleep. `203.0.113.150` is a home-type connection in Aurora, but it's new to Brightwater's Microsoft 365, and the session ID ties it to the stolen cookies.

## What happened
- Thu 10 Dec, 8:41 a.m. Mountain [15:41Z]: the malware ran and zipped the browser files. Whether the zip left the laptop is unknown.
- Tue 15 Dec, 2:12 to 2:44 a.m. [09:12 to 09:44Z]: the session downloaded 38 files, including `Owner Payout Bank Details.xlsx` and lease applications, and searched mail for `wire`, `bank details` and `ACH`.
- The logs we reviewed show nothing further from that address, but nothing shows the session has ended, so it may still work.

## What we've done
We reviewed Brightwater's sign-in, audit and laptop logs. In what we reviewed, we found no inbox rules and no other users signing in from `203.0.113.150`. We're sending the timeline to Tactical Response.

## What you need to do
1. **Now:** In Microsoft Entra, revoke Alyssa's sessions, then reset the password (`revoke-sessions-and-reset-password.md`). A reset alone leaves the stolen session working. `Revoke-MgUserSignInSession -UserId alyssa.moreno@brightwaterpm.example.com`. Give the new password by phone or in person.
2. **Now, at the same time:** Have Brightwater check every payment or owner bank-detail change since 2:12 a.m. Tuesday, confirming by phone on a known number. The attacker took bank details and searched for payment terms. (Not in the KB: analyst to confirm.)
3. **Today:** Review Alyssa's MFA methods and remove any they don't recognise (`review-mfa-methods.md`). Check the Entra audit log for **User registered security info** events since Thursday.
4. **Today:** Change every password saved in Edge on `BWP-LT-07`, not only Microsoft 365. `Login Data` was copied.
5. **This week:** Rebuild `BWP-LT-07`, or follow Tactical Response's advice (`respond-to-infostealer.md`). A clean scan doesn't prove nothing else was left.

## What happens next
Our next update is due by 10:30 a.m. Mountain today [17:30Z]. We'd like a call now to agree steps 1 and 2 and who does them. After the revoke, we'll watch for any sign-in from `203.0.113.150`.

SOC Support
