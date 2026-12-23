**Subject:** NFB-LT-03 can't be released yet: malware still scheduled to restart (action needed this morning)

Hi Jim,

We can't release `NFB-LT-03` this morning. A scheduled task on the laptop relaunches the malware every hour, so releasing it now would let it reach the attacker's server. Diane can work from another device in the meantime.

## What happened
- At 2:46 p.m. Eastern on Wednesday 30 December (19:46 UTC), Excel opened `Q4_Accruals_Final.xlsm` from an Outlook attachment. A macro started hidden PowerShell, which connected to `203.0.113.60`, a hosting-provider address this client had never contacted before.
- We isolated the laptop at 2:49 p.m. (19:49 UTC), about three minutes after the file opened, to stop malware that could keep running or spread. We know it stopped Diane's year-end accruals and that her controller is upset.
- In the logs we found a scheduled task, `\OneDriveSyncHelper`, created at 2:47 p.m. (19:47 UTC). It runs `rundll32.exe C:\Users\diane.prescott\AppData\Local\Temp\upd.dll,Start` every hour. Each launch since isolation, most recently 7:47 a.m. today (12:47 UTC), has tried to reach `203.0.113.60` and been blocked.

## What we've done
We isolated the laptop and ended the PowerShell and `rundll32.exe` processes. The sign-in logs we reviewed show no sign-in from `203.0.113.60`, and Diane's sign-ins there come from her usual Atlanta addresses. Removal runs through our agent, which still works while the laptop is isolated, so there is nothing for your team to do on the laptop.

## What you need to do
1. **Now**, at the same time: reset Diane's password and revoke her sessions, because the malware ran as her (`revoke-sessions-and-reset-password.md`): `Revoke-MgUserSignInSession -UserId diane.prescott@northgatefreight.example.com`. If her account syncs from on-premises Active Directory, reset it there. Once that's done, she can work from another computer or Microsoft 365 on the web.
2. **Now**, at the same time: tell staff not to open `Q4_Accruals_Final.xlsm` on any device, so it can't run elsewhere.
3. **Today:** tell us whether anyone else received that email. We have no mail logs for it.

Please leave the laptop isolated. Once removal is confirmed, we'll release it, or you can ask us to. We can't give a release time yet. Before we release it, we'll check that the task hasn't launched again, and nothing has been blocked, for more than an hour.

## What happens next
Our next update will come by 12:20 p.m. Eastern today (17:20 UTC). We'd like to offer a call this morning to go through the reset, how Diane keeps working, and what to tell the controller.

SOC Support
