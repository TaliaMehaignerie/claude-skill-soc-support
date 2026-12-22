<!-- DRAFT by Claude for the author to review and rewrite in their own words. -->
# Verify an unknown remote-access tool

**Use when:** remote-access software (ScreenConnect, AnyDesk, TeamViewer and similar) is installed or running on a computer, and it may not be the partner's own tool. Attackers use these legitimate programs because security tools often trust them.

## Steps
1. **Find how it was installed.** Look for event 7045 (new service) in the System log and event 4688 (process created) in the Security log. Note the installer's path and its parent process. An installer run from a user's Downloads folder with a browser as its parent means someone downloaded it, not that the partner's tooling deployed it.
2. **Find where it connects.** The service's image path often names the relay server (for ScreenConnect, the `h=` value). Event 5156 shows outbound connections and their IPs. Enrich the IP: a hosting provider with no history is a warning sign.
3. **Compare with the partner's own tooling.** Check which remote-management agent runs on the client's computers (its service and processes appear every day). If the partner already uses a different tool, a second one appearing on one PC needs an explanation.
4. **Check what happened in the session.** Look for processes started by the tool's service after it connected: `cmd.exe`, PowerShell, `whoami`, `systeminfo`, `net user`, `net localgroup administrators`. These are an intruder getting their bearings, not a support technician fixing something.
5. **Ask the partner, "Is this your tool?"** Give them the service name, relay server and install time so they can check their own records and any vendors who support the client.
6. **Escalate to Tactical Response in parallel.** Don't wait for the answer when the install came from a browser download or an unusual parent process, or when the session ran reconnaissance commands. Send the full timeline.
7. **Ask the partner to talk to the user.** How the installer reached the computer (a phone call from a fake "support" person, an email, a website) is usually not in the logs, and it tells you who else may have been targeted.

## What to tell the partner
Say what was installed, when, how and where it connects, and what the session did, in that order. Ask whether it's theirs or a vendor's. If they ask you not to isolate the computer, pass the request to Tactical Response with the business reason; don't promise either way, because containment is their decision.

## After Tactical Response's investigation
Removing the tool means uninstalling the service, deleting its program folder, and blocking the relay server at the firewall. Change passwords for accounts used on the computer, since the intruder had full control while connected. Check the client's other computers for the same service name or relay server.

## Caveats
Don't uninstall the tool before Tactical Response has looked: it destroys evidence and may not remove what the intruder added. A tool the partner does recognize can still be misused if its account was compromised, so "it's ours" isn't the end of the question when the session looks wrong.
