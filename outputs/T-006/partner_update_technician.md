**Subject:** Diane's laptop (`NFB-LT-03`): why it was isolated and what has to happen before it's released

Hi Jim,

We know the isolation stopped Diane's year-end accruals and left Northgate Freight Brokers' controller unhappy with Clearpath. That is a real cost, and we want the laptop back in use as soon as it is safe. It can't be released yet: malware is still on it and is still trying to reach the attacker.

## What happened
- At 2:46 p.m. Eastern on Wednesday, 30 December [19:46 UTC], Diane opened `Q4_Accruals_Final.xlsm` from an Outlook email. A hidden program in the file connected to a server at an overseas hosting company that Northgate has never contacted before.
- We isolated the laptop at 2:49 p.m. [19:49 UTC] to cut that connection. We isolate straight away because waiting for a call would have left the laptop connected to the attacker. We've noted your point about the call.
- The malware also created a task that restarts it every hour. It has tried to reconnect 17 times since, most recently at 7:47 a.m. Eastern on Thursday [12:47 UTC]. The isolation blocked every attempt. If we released the laptop now, the next one would get through.

## What we've done
We stopped the running programs and reviewed the logs we have for the laptop, the other computers and Diane's Microsoft 365 sign-ins. They show no sign of the same activity elsewhere and no unfamiliar sign-ins for Diane. We don't yet know what the attacker took in the two minutes before isolation.

## What you need to do
1. **Now:** ask your technician to remove the hourly task and the file it runs, following our article `release-host-isolation.md`. The steps are in the article, and we can walk through them on a call.
2. **Now, at the same time:** keep Diane working. Her sign-ins look normal in the logs we reviewed, so she can use another computer or Microsoft 365 on the web. Please don't open the attachment on any other device. Have your technician reset her password as a precaution, because the malware ran as her.
3. **Today:** tell us when the removal is done. We'll check the logs for a full hour with no relaunch and no blocked connection, then release the laptop.

## What happens next
We'll send the next update by the next business day, or sooner once you tell us the removal is complete. We can't give a release time until the cleanup is done and checked. If a call would help with the controller or the cleanup, give us a time and we'll set it up.

SOC Support
