**Subject:** Northgate Freight's CFO laptop: why it's isolated and what has to happen before release

Hi Jim,

We know the laptop was cut off at 2:49 p.m. Eastern on Wednesday, 30 December (19:49 UTC), in the middle of Diane's year-end accruals, and that Northgate Freight Brokers' controller is unhappy about it. You told us nobody called first. The short answer to your question: we can't release `NFB-LT-03` yet, because the malware left something behind that is still trying to call out. Below is what has to happen first.

## What happened
- At 2:46 p.m. Wednesday (19:46 UTC), the laptop opened `Q4_Accruals_Final.xlsm` from an Outlook email. A macro in it started a hidden program that contacted `203.0.113.60`, a rented server in Prague that Northgate Freight had never connected to before.
- The malware also created a scheduled task that restarts it every hour. Since isolation it has tried to call out 17 times, and isolation blocked every attempt. The latest we can see was 7:47 a.m. Thursday (12:47 UTC).

## What we've done
We isolated the laptop and stopped the running programs. The logs we have show no Microsoft 365 sign-in from that server, and none for Diane since 9:38 a.m. Wednesday, before the isolation. We haven't yet checked other computers.

## What you need to do
1. **Now:** keep `NFB-LT-03` isolated. Releasing it would let the malware reach the attacker's server.
2. **Now, at the same time:** get Diane working from another computer, or from Microsoft 365 in a browser. Isolation doesn't affect that. Don't open `Q4_Accruals_Final.xlsm` on any other device.
3. **Today:** reset Diane's password, as a precaution because the malware ran under Diane's account.

## What happens next
Before release, the task and the file it runs must be removed, and the logs must then show a full hour with no new launches. Removal runs through our agent, which still works during isolation (steps are in `release-host-isolation.md`). We can't promise a release time yet. Once those checks pass, we release the laptop from the SOC console, or you can ask us to.

Our next update will come by 12:20 p.m. Eastern today (17:20 UTC). We'd also like to offer a call this morning to go through this and what you can tell the controller.

SOC Support
