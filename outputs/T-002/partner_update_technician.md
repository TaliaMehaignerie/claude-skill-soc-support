**Subject:** Noah Brennan's impossible travel alert looks like a VPN, no lockout needed yet

Hi Maya,

On the logs we have, no: please don't reset Noah's password or sign him out yet. One quick question to Noah should settle it, and it won't interrupt his deadline.

## What happened
- At 7:22 a.m. Central on Thursday, 10 December [13:22 UTC], Noah signed in from Chicago (`198.51.100.140`, a residential Prairie Cable connection). At 8:02 a.m. [14:02 UTC] he signed in from Amsterdam (`192.0.2.81`), which is a Driftline VPN exit server shared by that service's customers.
- In the logs we reviewed (they start 10 November), Noah's account signed in from `192.0.2.81` 30 times on 11 days, from 11 November on. The browser and app details match his Chicago sign-ins, and MFA was satisfied by his existing session each time. No other account used that address.
- The logs we reviewed show no inbox rules, forwarding or MFA changes. Activity from that address after our alert (to 8:54 a.m. [14:54 UTC]) was the same mail and project-file use as before.

You told us Noah hasn't left Chicago as far as you know. That fits a VPN, which makes a computer look like it is somewhere else. Our confidence is medium: his answer would settle it.

## What we've done
We reviewed Noah's sign-in and audit logs, checked both addresses, and looked for activity after our alert. A reset or sign-out would be done in Lindgren & Ortiz Architects' Microsoft 365, so those are steps for your team, and the logs don't call for them now.

## What you need to do
1. **Now:** ask Noah whether he uses a VPN, and whether it is Driftline VPN. A short message is enough, and he stays signed in.
2. **Today:** reply with his answer. If he doesn't use one, doesn't recognise it, or you can't account for the Amsterdam sign-ins, treat the account as compromised: reset his password and revoke his sessions together, following `revoke-sessions-and-reset-password.md`. In the Entra admin center, select **Users**, then his account, then **Reset password**, then **Revoke sessions**. Or run `Revoke-MgUserSignInSession -UserId noah.brennan@lindgrenortiz.example.com`. Then review his MFA methods (step 5 of that article), and tell us so we can re-assess.
3. **This week:** nothing further if he confirms the VPN.

If these alerts keep bothering Claire, worth considering a company VPN with dedicated addresses, which can be added as a trusted named location. Please don't trust Driftline's address: every customer of that service shares it.

## What happens next
We'll send the next update by 9:20 a.m. Central on Monday, 14 December [15:20 UTC]. We don't think a call is needed unless Noah's answer changes the picture.

SOC Support
