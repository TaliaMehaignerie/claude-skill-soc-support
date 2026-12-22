Hi Derek,

Yes, it's very likely that the installer, `Pinecrest_Invoice_Portal.ClientSetup.exe`, on PVC-FD-02 at Pinecrest is malicious. This incident has been escalated to Tactical Response, our incident response team, and whether or not the PC will be isolated is up to them. 

Our logs show that at 9:12 a.m. Eastern, Tasha's account ran `Pinecrest_Invoice_Portal.ClientSetup.exe` from the Downloads folder, likely downloaded from a browser. This installed and automatically started `ScreenConnect Client (5c1e8f2a9b7d4e60)`, which connected to its relay server: `relay.helpdesk-portal.example.com` at 203.0.113.88, associated with Coldharbor Hosting in Frankfurt. A remote session started at 9:27 a.m. Eastern and ran the following commands through ScreenConnect: `whoami /all`, `systeminfo`, `net localgroup administrators`, `net user`. All are common indicators of a malicious actor getting their bearings in a system. Our logs end at 9:31 a.m. Eastern, so we don't know what happened since then. 

Tactical Response will handle the investigation, and I'll pass along your request not to isolate the computer. In the meantime, please do the following:
1. Your TidePool agent is running normally on PVC-FD-02. Can you confirm that neither Copperline nor a vendor installed ScreenConnect?
2. Ask Tasha how the installer reached the computer (a phone call from a fake "support" person, an email, a website). Verify that no one else was targeted. Our logs show that ScreenConnect isn't installed on any other computer at the clinic.
3. Please do not uninstall the ScreenConnect software. It contains evidence that Tactical Response needs for their investigation. 

Can we schedule a call for [time] to discuss next steps?

Best,
[Name]