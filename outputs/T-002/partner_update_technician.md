**Subject:** Noah Brennan's impossible-travel alert: likely his own VPN, one check needed

Hi Maya,

No, we don't think you need to reset Noah's password or sign him out right now, so he can keep working to his deadline. One quick check with him settles it.

## What happened
- Noah signed in from Chicago at 7:22 a.m. Central on Thursday, 10 December [13:22 UTC], then from Amsterdam at 8:02 a.m. [14:02 UTC] using `192.0.2.81`. That address is an exit server of Driftline VPN, a commercial VPN service, which makes a computer look like it is somewhere else.
- In the 31 days of sign-in logs we have (10 November to 10 December), Noah signed in 66 times through Driftline: 36 from `192.0.2.80` and 30 from `192.0.2.81`, on 21 different days. Both addresses are the provider's; no other account appears from either. The browser and Office apps match his Chicago sign-ins.
- On Claire's worry: in the logs we reviewed, we found no new inbox rules, forwarding, password or MFA changes, and his activity after the alert is the same Outlook and SharePoint use we see from the VPN on earlier days.
- We can't tell from logs whether Noah himself uses Driftline. He needs to confirm.

## What we've done
We reviewed Noah's full sign-in history, the audit log for rule, forwarding, MFA and password changes, and the IP details for both addresses. We've rated this Low, with medium confidence until Noah answers.

## What you need to do
1. **Now:** ask Noah one question: does he use a VPN on his work computer, and is it Driftline? A message is enough, so it won't interrupt his deadline. Only he can confirm it.
2. **Now, only if he says no or isn't sure:** revoke his sessions and reset his password together (KB `revoke-sessions-and-reset-password.md`): `Revoke-MgUserSignInSession -UserId noah.brennan@lindgrenortiz.example.com`, and review his MFA methods before unblocking. Together, because a reset alone leaves existing sessions working.
3. **Today:** reply with his answer so we can close this out, or treat it as a compromise if he doesn't recognise the VPN.

## What happens next
We'll send the next update by 9:20 a.m. Central on Monday, 14 December. A call isn't needed unless Noah doesn't recognise the VPN.

If Noah wants fewer alerts, worth considering a company VPN with dedicated addresses. Please don't add Driftline's addresses as a trusted named location: other customers share those servers.

SOC Support
