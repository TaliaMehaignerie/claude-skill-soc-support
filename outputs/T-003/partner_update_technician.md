**Subject:** Unknown ScreenConnect on Pinecrest's front desk PC (`PVC-FD-02`): action needed now

Hi Derek,

Yes, this needs attention. TidePool isn't involved: this is a different remote-access product, and what it did after installing looks like someone exploring the PC, not routine support.

On isolation: we haven't isolated `PVC-FD-02`. We're sending Tactical Response your request, with the reason (front desk check-in, busy morning). Containment is their decision, so we can't promise either way.

## What happened
- 9:12 a.m. Eastern on Monday, 14 December (14:12 UTC): `Pinecrest_Invoice_Portal.ClientSetup.exe` ran from `tasha.greene`'s Downloads folder, started by Microsoft Edge. At 9:13 a.m. (14:13 UTC) it installed the service `ScreenConnect Client (5c1e8f2a9b7d4e60)`, which starts automatically as LocalSystem.
- It connected to `relay.helpdesk-portal.example.com` (`203.0.113.88`, a Frankfurt hosting provider Pinecrest has no history with).
- Between 9:29 and 9:31 a.m. (14:29 to 14:31 UTC) the service ran `whoami /all`, `systeminfo`, `net localgroup administrators` and `net user`.
- The logs we have show nothing after 9:31 a.m., but we can't tell whether the connection is still open.

## What we've done
We reviewed the System and Security logs we have. The service appears only on `PVC-FD-02`, and we saw no new accounts or scheduled tasks. We don't have Microsoft 365 sign-in logs for this ticket, so we haven't checked those.

## What you need to do
1. **Now, at the same time:** tell us whether you or a vendor deployed this ScreenConnect client (details above). Also ask Tasha Greene how they got the installer (email, website, phone call?) and whether anyone asked them to install anything. This isn't about blame; the answer shows who else may be targeted.
2. **Now:** tell us what the front desk needs to keep working (for example, whether check-in can move to another PC), so Tactical Response can weigh it.
3. **Now:** don't uninstall ScreenConnect or delete its folder yet. That destroys evidence and may not remove what was added.
4. **Today:** search Pinecrest's other PCs for the service `ScreenConnect Client (5c1e8f2a9b7d4e60)` or the relay name.
5. **Today, once Tactical Response says it's clear:** uninstall the service, delete `C:\Program Files (x86)\ScreenConnect Client (5c1e8f2a9b7d4e60)`, block `relay.helpdesk-portal.example.com` at the firewall, and change passwords for accounts used on `PVC-FD-02`, including `tasha.greene` (the intruder had full control while connected).

## What happens next
Our next update will come by 2:05 p.m. Eastern (19:05 UTC) today. We recommend a call now to settle steps 1 and 2 and agree who does steps 4 and 5. Reply with a good number, or call us.

SOC Support
