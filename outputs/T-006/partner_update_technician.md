**Subject:** Northgate's CFO laptop: why it's isolated and what has to happen before release

Hi Jim,

Diane's year-end accruals were interrupted, her controller is unhappy with Clearpath, and you need the laptop back this morning. We understand what that cost you, and we want her working again.

The short answers: we can't release the laptop yet, because the malware is set to restart on it. We'll remove it first, then release the laptop. Diane can work from another computer meanwhile.

## What happened
- At 2:46 p.m. Eastern on Wednesday 30 December [19:46 UTC], Diane's laptop opened `Q4_Accruals_Final.xlsm`, an Outlook attachment. A macro in it started a hidden program that connected to `203.0.113.60`, a hosting-provider server Northgate Freight Brokers has never contacted before.
- We isolated the laptop at 2:49 p.m. Eastern [19:49 UTC], three minutes after the file opened.
- The malware had also created a scheduled task, `\OneDriveSyncHelper`, that restarts it every hour. It has restarted every hour since, most recently at 7:47 a.m. Eastern today [12:47 UTC]. Isolation blocked each connection, and releasing the laptop now would let it connect out.
- In the Microsoft 365 sign-in records we reviewed, nothing came from that server. We haven't yet checked whether anyone else received the file.

You told us nobody called before the isolation. We'd be glad to walk you and Diane's controller through it on a call today.

## What we've done
We isolated the laptop and ended the running malware processes. Next we'll remove the task and its file through our agent, so nobody needs to touch the laptop. We'll then check the logs for more than a full hour for any restart before we release it.

## What you need to do
1. **Now:** Have Diane continue the accruals from another computer, or from Microsoft 365 in a web browser. The isolated laptop can't reach the internet or email.
2. **Now, at the same time:** Tell Northgate's staff not to open `Q4_Accruals_Final.xlsm` on any device, because it would run the same macro.
3. **Today:** Have your technician reset Diane's password, because the malware ran under her account.

## What happens next
We'll update you by the next business day, or sooner once the laptop is released. We can't give a release time, because it depends on the cleanup checks. To set up the call, reply with a time.

SOC Support
