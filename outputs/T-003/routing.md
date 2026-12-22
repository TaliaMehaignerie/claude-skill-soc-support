# Routing decision: T-003

| Field | Value |
| --- | --- |
| Owner | Tactical Response |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | recommended (becomes required if the partner hasn't acknowledged the written update within 4 hours, by 2026-12-14T19:05:00Z) |

## Why
The matrix rule for `unauthorized_remote_access` says to ask the partner "is this your tool?" but escalate to Tactical Response in parallel, and not to wait on the answer when the install came from a browser download or an unusual parent process. Here `msedge.exe` started the installer from Downloads (`log:windows_security 2026-12-14T14:12:31Z`), and the service then ran reconnaissance commands. The call is recommended because only the partner can answer "is this your tool?" and the isolation request is theirs to explain.

## What would change this route
- The partner shows the ScreenConnect client was deployed by them or a vendor, **and** the recon commands are explained. Tactical Response could then hand back to SOC Support, though per the KB, "it's ours" isn't the end of the question if the session looks wrong.
- Evidence the same service or relay is on other PCs, or that a Microsoft 365 account was signed in from the relay or another attacker address. That would meet the Critical criterion "compromise spans more than one area", raising severity to Critical with a required call.
- Evidence that `tasha.greene` is a finance, executive or administrator account and the access isn't contained: raise one level (matrix modifier).
- The partner reports money moved or data left: raise one level.

## Escalation note
**Summary:** ScreenConnect client `ScreenConnect Client (5c1e8f2a9b7d4e60)` installed on `PVC-FD-02` at 2026-12-14T14:13:09Z from `Pinecrest_Invoice_Portal.ClientSetup.exe` (Downloads, parent `msedge.exe`, user `tasha.greene`). It runs as LocalSystem and starts automatically. Relay: `relay.helpdesk-portal.example.com` / `203.0.113.88`, Coldharbor Hosting (hosting, Frankfurt), no prior history for this client.

**Key evidence:** recon commands `whoami /all`, `systeminfo`, `net localgroup administrators`, `net user` at 14:29:05Z to 14:31:29Z, run by the service. Last event seen is 14:31:29Z. The partner's own tool is TidePool, which is a different product. Full timeline is in the triage record.

**Partner position:** the partner (Derek Haas, Copperline Managed Services) asks us not to isolate `PVC-FD-02`; it's the front desk check-in PC and it's a busy morning. Per the KB, we pass this to you with the business reason and have promised the partner nothing either way. SOC Support has not isolated the PC. The draft partner update asks them not to uninstall the tool before you've looked.

**Still open:** whether the partner recognizes the tool; how the installer arrived (to be asked of the user); whether the connection is live; whether other PCs or Microsoft 365 are affected (no sign-in logs available to us).
