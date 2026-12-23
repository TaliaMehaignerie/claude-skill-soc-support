<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Releasing a host from isolation

**Use when:** a partner asks why a computer was isolated, or wants it back on the network.

## What isolation does
Isolation cuts a computer off from the network, apart from its connection to the SOC's agent, so malware on it can't reach its server or spread. The user can still log on, but can't reach the internet, email or shared files. The SOC isolates a computer when a detection shows malicious activity that could continue or spread.

## Before releasing
1. **Confirm what was detected and that it's been removed.** Release only once remediation is complete, or the malware picks up where it left off.
2. **Look for persistence the first alert didn't mention.** Check for scheduled tasks created around the detection (event 4698), new services (7045) and startup entries. A sign it's still active: blocked outbound connections (event 5157) from the same program at regular intervals after isolation.
3. **Remove what was found.** The SOC removes it through its agent, which keeps working during isolation; the partner doesn't need to do anything on the computer. For a scheduled task, for example: `Get-ScheduledTask -TaskName "<name>"` to confirm it, then `Unregister-ScheduledTask -TaskName "<name>" -Confirm:$false`, then delete the file it ran.
4. **Check the logs again after removal.** No new launches and no blocked connections from the removed program for a full cycle (for an hourly task, more than an hour) shows the persistence is gone.

## Releasing
Release the host from the SOC console, or ask the SOC to release it, once steps 1 to 4 are done. Watch for new detections on the host for the next day.

## Keeping the user working meanwhile
If the user's account shows no suspicious sign-ins, they can usually keep working from another computer or from Microsoft 365 on the web. As a precaution, reset the user's password if the malware ran as them.

## What to tell the partner
Acknowledge the impact first and specifically (the deadline, the work that stopped), without apologizing for the isolation itself. Then explain in plain terms what was detected and why isolating was the safe choice, what has to be removed before release and roughly what that involves, and how the user can keep working meanwhile. Offer a call if the partner is upset.

## Caveats
Don't promise a release time before remediation is done, and don't call a real detection a false positive to smooth things over. If the partner asks for a manager, makes a formal complaint or threatens to leave, bring in Support Leadership (matrix).
