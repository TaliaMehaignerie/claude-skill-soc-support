<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# A log source stopped sending to the SIEM

**Use when:** a partner reports that logs from a device (often a firewall's syslog) have stopped arriving in the SIEM, or a data-health notice says a source has gone silent.

## Steps
1. **Find the last event received** from the source, to the second. That's where the gap starts.
2. **Look at the last few events before the gap.** Firewalls log their own admin activity. An admin login followed by a configuration change to the logging settings (for example, the syslog server, port or protocol) right before the silence usually explains it. Note who made the change, from which IP, and exactly what changed.
3. **Enrich the admin's IP.** A change from the partner's own network by a known admin account is most likely a routine change gone wrong. A change from an unknown IP, or one that switched logging off, could be an attacker hiding their tracks: treat that as a security finding and escalate.
4. **Check the other log sources.** If endpoint and sign-in logs kept arriving, the client isn't unmonitored, just missing one view. Say exactly which sources are still flowing.
5. **Hand off to Product Support** (data ingestion is theirs, matrix). Include: the source, the last event received, the change and who made it, and what's still flowing.

## What to tell the partner
Answer "are we blind?" first, with what is still being collected. Then say what the logs show just before the gap, as facts: the time, the setting that changed and the account that changed it. Suggest checking that setting (for example, setting the syslog port back to what the collector expects) and say Product Support has the details. Ask them to confirm once events arrive again.

## Caveats
Don't blame the partner, even when their own account made the change: say what the logs show and focus on fixing it. Don't say the collector is down unless something shows that. Events the device logged during the gap are usually lost, so if the gap might hide a security event, check the other sources for that period.
