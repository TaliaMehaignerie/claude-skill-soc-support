**Subject:** Fernhill Legal firewall logs: cause found, a syslog port change

Hi Rachel,

Short answers: we're not blind on Fernhill Legal, and we see no sign our collector is down. The firewall's own log shows its syslog port was changed just before the logs stopped.

## What happened
- We're still receiving Fernhill Legal's Windows security and Microsoft 365 sign-in logs (latest seen in what we queried: about 8:20 a.m. and 8:38 a.m. Pacific on Wednesday, 17 December). What's missing is the firewall's view.
- `FHL-FW-01`'s last event reached us at 3:42 p.m. Pacific on Monday, 14 December [2026-12-14T23:42:03Z].
- Just before that, the firewall logged an admin login by `tlarsen` at 3:38 p.m. [23:38:14Z] and, at 3:41 p.m. [23:41:58Z], a change to `log.syslogd.setting`: port `514->5140` for `192.0.2.10`. That is our collector, which listens on UDP 514.
- Both events came from `198.51.100.60`, which we identified as Larchmont Systems' office network. That differs from your understanding that nobody touched the firewall, so it's worth asking around.

## What we've done
We found the cause above and checked Windows and sign-in logs for anything unusual. In the records we reviewed there was none, but those checks were targeted, not a full review of the gap. We're passing the timeline to Product Support.

## What you need to do
1. **Now:** On `FHL-FW-01`, set the syslog port back to 514 so it matches the collector. The firewall is sending to the wrong port.
2. **Now, at the same time:** Ask your team whether `tlarsen` is one of yours and made this change at about 3:41 p.m. Pacific on 14 December. If nobody recognises it, tell us straight away, because that changes how we treat this.
3. **Today:** Reply here when firewall events are arriving again, so we can confirm on our side.

Firewall events from 3:42 p.m. on 14 December until the fix are usually lost, so expect a gap in that view.

## What happens next
We'll send the next update by 9:10 a.m. Pacific on Monday, 21 December. We don't need a call for this one.

SOC Support
