**Subject:** Fernhill Legal firewall logs: a syslog port change, one setting to check today

Hi Rachel,

You're not blind on Fernhill Legal. Only the firewall view is missing. Windows security events and sign-in logs kept arriving through at least 8:52 a.m. Pacific on Thursday 17 December [16:52:55Z] and 8:38 a.m. [16:38:42Z]. Nothing we reviewed shows the collector going down, though we haven't queried the collector itself. The firewall's own log points to a setting change instead.

## What happened
- 3:38 p.m. Pacific on Monday 14 December [23:38:14Z]: an admin login to `FHL-FW-01` as `tlarsen` from `198.51.100.60`, which is Larchmont Systems' office network.
- 3:41 p.m. [23:41:58Z]: the same account changed `log.syslogd.setting` with `port[514->5140]`, server `192.0.2.10`.
- 3:42 p.m. [23:42:03Z]: "Syslog settings reloaded". It was the last event we received.

You told us nobody has touched the firewall as far as you know, so it's worth finding out who `tlarsen` is.

## What we've done
We reviewed the firewall's last events and checked the other Fernhill Legal sources for the gap. In the Windows and sign-in records we reviewed, we found no sign of attacker activity. We're passing this timeline to Product Support, who handle missing log data. They haven't yet confirmed what they'll do.

## What you need to do
1. **Today:** check the syslog setting on `FHL-FW-01`. If your collector listens on 514, set the port back to 514. We can't see the collector's port from here. Events the firewall logged during the gap are usually lost, so don't expect them to backfill.
2. **Today, at the same time:** tell us who `tlarsen` is and whether the change was planned. If it wasn't made by your team, tell us straight away, because we'd then treat it as a security finding.
3. **Today, once the port is changed:** let us know when firewall events appear in the SIEM again.

## What happens next
We'll send the next update by 9:10 a.m. Pacific on Monday 21 December [17:10Z]. We don't think a call is needed. If your answer on `tlarsen` changes that, we'll say so.

SOC Support
