# Routing decision: T-003

| Field | Value |
| --- | --- |
| Owner | Security Operations / Tactical Response |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | recommended now; required if the partner hasn't acknowledged the written update within 4 hours (matrix: High) |

## Why
Category `unauthorized_remote_access`: "Ask the partner 'is this your tool?' before assuming malice, but escalate to Tactical Response in parallel. Do not wait on the answer when the install came from a browser download or an unusual parent process." Here the installer ran from Downloads with `msedge.exe` as parent, and the tool's service then ran `whoami /all`, `systeminfo`, `net localgroup administrators` and `net user`, so we escalate without waiting for the partner. The call is recommended because the partner has a decision only they can make (is it their tool?) and has asked us not to isolate.

## What would change this route
- The partner shows the tool is theirs or a vendor's, installed on purpose, and the commands were a technician's work: this would lower to Low and could return to SOC Support. Note the KB caveat: "it's ours" doesn't end the question if the session looks wrong.
- Evidence of a second computer or an account sign-in in Microsoft 365 tied to this activity: compromise across more than one area, which meets a Critical criterion and the `identity_and_endpoint_compromise` route (Tactical Response owns it, SOC Support leads the call).
- The partner asks for a manager, files a complaint or threatens to leave over the isolation question: bring in Support Leadership.

## Escalation note
**Summary:** An unapproved ScreenConnect client is installed on front desk PC `PVC-FD-02` at Pinecrest Veterinary Clinic (partner: Copperline Managed Services, Derek Haas, service manager). Severity High, confidence high.

**Key evidence (UTC, 2026-12-14):**
- 14:12:31Z `Pinecrest_Invoice_Portal.ClientSetup.exe` run from `C:\Users\tasha.greene\Downloads`, parent `msedge.exe`; 14:12:44Z silent `msiexec` of `setup.msi` (ScreenConnect 25.4.12.9331).
- 14:13:09Z service `ScreenConnect Client (5c1e8f2a9b7d4e60)` installed (7045), auto start, `LocalSystem`, relay `relay.helpdesk-portal.example.com` port 8041.
- 14:13:15Z outbound to `203.0.113.88:8041`: Coldharbor Hosting, Frankfurt, AS64509, hosting; no prior connections from this client.
- 14:27:40Z `ScreenConnect.WindowsClient.exe RunRole`; 14:29:05Z to 14:31:29Z `whoami /all`, `systeminfo`, `net localgroup administrators`, `net user` run from the service.
- Logs end at 14:31:29Z on `PVC-FD-02`; we can't say whether the session is open. No ScreenConnect service on other hosts in the logs we have.

**Partner request:** please don't isolate `PVC-FD-02`; it's the front desk check-in computer and they're mid busy morning (ticket created 15:05Z, 10:05 a.m. Eastern). Containment is your decision; we haven't promised either way.

**Told to the partner (draft, not yet sent):** what was installed, when and how, where it connects, what the session did; asked whether it's their tool; asked them to leave it installed, ask the user how she got the file, and check other computers.

**Open:** is it the partner's tool; how the installer arrived; whether the session is live; what was accessed; removal, relay block and password changes after your review (KB: not before).
