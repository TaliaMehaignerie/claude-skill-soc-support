**Subject:** Unapproved remote access tool on PVC-FD-02 at Pinecrest Veterinary Clinic: action needed now

Hi Derek,

Yes, this needs attention now. The logs show a ScreenConnect client installed from a browser download, and someone ran commands through it.

## What happened
- 9:12 a.m. Eastern on Monday, 14 December [14:12Z]: `tasha.greene` ran `Pinecrest_Invoice_Portal.ClientSetup.exe` from Downloads, started by Microsoft Edge. It silently installed the service `ScreenConnect Client (5c1e8f2a9b7d4e60)` at 9:13 a.m. [14:13:09Z], set to start automatically as `LocalSystem`.
- Seconds later it connected out to `203.0.113.88`, a Coldharbor Hosting server in Frankfurt that Pinecrest hasn't connected to before.
- 9:29 to 9:31 a.m. [14:29:05Z to 14:31:29Z]: the service ran `whoami /all`, `systeminfo`, `net localgroup administrators` and `net user`. That is someone looking around. Our logs end at 9:31, so we can't tell whether the session is still open.

## What we've done
We're escalating to Tactical Response now, without waiting for your answer. On isolation: we're passing your request and the reason (front desk, busy morning) to them. Containment is their decision, so we can't promise either way yet.

## What you need to do
1. **Now, at the same time:** check your records and vendors. Is `ScreenConnect Client (5c1e8f2a9b7d4e60)`, relay `relay.helpdesk-portal.example.com`, installed 9:13 a.m., yours? The only service we see running daily on Pinecrest PCs is `TidePool Agent`, and we can't tell whose it is. Reply either way. If it's yours, tell us who ran it.
2. **Now, at the same time:** ask Tasha how the installer reached her (phone call, email or website). The logs don't show this, and it tells us who else may be targeted.
3. **Now:** leave the software installed. Removing it before Tactical Response looks destroys evidence.
4. **Today:** check Pinecrest's other computers for that service name or relay. The logs we have show it only on `PVC-FD-02`, but we haven't seen beyond 9:31 a.m.

Uninstalling the service, blocking the relay at the firewall and changing passwords for accounts used on that PC come after Tactical Response has looked. We'll tell you when.

## What happens next
Our next update will come by 2:05 p.m. Eastern today. If we haven't heard back by then, we'll phone you. We'd also like a short call once you've checked step 1, to agree the next steps.

SOC Support
