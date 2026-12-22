# Call-prep brief: T-003

**Call:** Derek Haas, service manager, Copperline Managed Services  ·  **Severity:** High  ·  **Call is:** recommended (required if the written update isn't acknowledged within 4 hours)

## Purpose
Get a firm answer on "is this your tool?" and put Derek's request not to isolate `PVC-FD-02` in front of Tactical Response with the business reason, now rather than after the update is read.

## The one thing they must agree to
Check their records and vendors for `ScreenConnect Client (5c1e8f2a9b7d4e60)` / `relay.helpdesk-portal.example.com` right away, answer us, and leave the software installed (no uninstall) until Tactical Response has looked.

## Three key facts
1. 9:12 a.m. Eastern Monday, 14 December: `Pinecrest_Invoice_Portal.ClientSetup.exe` ran from `tasha.greene`'s Downloads with Edge as parent; the service installed at 9:13 a.m. and connected out to `203.0.113.88` (Coldharbor Hosting, Frankfurt, hosting provider, no prior connections from Pinecrest).
2. 9:29 to 9:31 a.m.: the service ran `whoami /all`, `systeminfo`, `net localgroup administrators`, `net user`. Our logs end at 9:31 a.m., so we don't know if the session is still open.
3. The only service seen on Pinecrest PCs each morning is `TidePool Agent`; no ScreenConnect before 9:13 a.m. on any host in our logs.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Is it worth worrying about? | Yes. A browser-downloaded installer, a hosting-provider connection and reconnaissance commands are what an intruder's first look looks like. |
| Can you leave the PC on the network? | Containment is Tactical Response's decision. We'll give them the front desk and busy-morning reason. We don't promise either way. |
| Could it be our own support session? | Possible, and it's the question we need answered. If yours: who ran the commands, and why from a download named like an invoice portal? Even if it's yours, the session still looks wrong. |
| What did they take? | Unknown. Our logs show only the four commands; we have no file or network-volume data and nothing after 9:31 a.m. Don't say none was taken. |
| How did it get there? | Unknown. Ask Tasha: call, email or website? That answer is partner-reported, and we'll record it as such. |
| Can we just uninstall it? | Not yet. It destroys evidence and may not remove what the intruder added. Removal, relay block and password changes follow Tactical Response's review. |
| Other computers? | The logs we have show it only on `PVC-FD-02` up to 9:31 a.m. Ask them to check theirs. |

## Remediation steps to walk through
1. Confirm whether the tool is theirs (`verify-unknown-remote-access-tool.md`, step 5).
2. Ask Tasha how the installer arrived (step 7).
3. Leave the tool in place pending Tactical Response (Caveats).
4. Check other computers for the same service name or relay (After Tactical Response's investigation).
5. After Tactical Response: uninstall the service, delete its program folder, block the relay at the firewall, change passwords for accounts used on `PVC-FD-02`.

## Suggestions for the partner (optional)
- Worth considering: a short warning to staff about downloads that carry the clinic's name, since this installer was named like an invoice portal (see `recognize-fake-help-desk-calls.md` for the staff-warning approach, if a phone call turns out to be the source).
- Worth considering: a way to tell staff and the MSP which remote tools are approved, since a second tool on one PC took analysis to rule out.

## Don't say
- That no data was accessed or taken.
- That we'll or won't isolate the PC, or when it will be resolved.
- That the intruder is gone, or still connected: we don't know.
- That the TidePool Agent is theirs: we haven't seen who owns it.

## Record afterward
- What they agreed to, and who does each step by when.
- Their answer on "is this your tool?" and what Tasha says (mark both as partner-reported).
- Whether Tactical Response has decided on isolation, and who told Derek.
- Next update due by 2026-12-14T19:05:00Z (2:05 p.m. Eastern).
