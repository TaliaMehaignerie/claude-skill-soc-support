# Call-prep brief: T-003

**Call:** Derek Haas, Service manager, Copperline Managed Services  ·  **Severity:** High  ·  **Call is:** recommended (required if the partner hasn't acknowledged the written update by 2026-12-14T19:05:00Z)

## Purpose
Get the partner's answer to "is this your tool?" and the business impact of isolating `PVC-FD-02`, so Tactical Response can decide containment.

## The one thing they must agree to
Leave ScreenConnect in place (no uninstall) until Tactical Response has looked, and answer today whether Copperline or a vendor deployed it.

## Three key facts
1. At 9:13 a.m. Eastern on Monday, 14 December (14:13:09Z), `ScreenConnect Client (5c1e8f2a9b7d4e60)` was installed from `Pinecrest_Invoice_Portal.ClientSetup.exe`, started by Edge from `tasha.greene`'s Downloads folder. It connects to `relay.helpdesk-portal.example.com` (`203.0.113.88`, Coldharbor Hosting).
2. Between 9:29 and 9:31 a.m. (14:29:05Z to 14:31:29Z) the service ran `whoami /all`, `systeminfo`, `net localgroup administrators` and `net user`.
3. Copperline's recorded tool is TidePool, which runs on all eight Pinecrest PCs. This is a different product.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Is it a worry? It might be our own remote support. | Our logs show a browser-downloaded installer, a hosting-provider relay with no history for Pinecrest and reconnaissance commands. That isn't how TidePool shows up. If Copperline or a vendor did deploy it, we need the record, and the commands still need an explanation. |
| Can you leave the PC alone? It's the front desk. | We haven't isolated it. We're passing your request and the reason to Tactical Response. Containment is their decision; we can't promise either way. Ask what check-in can fall back on. |
| Can we just uninstall it? | Not yet: it destroys evidence and may not remove what was added. After Tactical Response has looked: uninstall the service, delete the program folder, block the relay at the firewall. |
| Did they take anything? | Unknown. The logs we have show only the four commands; they can't show whether data was taken, or whether the connection is still open. We have no Microsoft 365 sign-in logs for this ticket. |
| How did it get there? | Unknown. The user can tell us (email, website, phone call). That answer is partner-reported until we see it in the logs. |
| Is it on other PCs? | The System log shows it only on `PVC-FD-02`. Ask Copperline to search the others by service name or relay. |

## Remediation steps to walk through
1. Confirm whether the tool is Copperline's or a vendor's (`kb:verify-unknown-remote-access-tool.md`, step 5).
2. Talk to Tasha Greene about how the installer arrived (step 7).
3. Search other PCs for the service name or relay (after-investigation section).
4. After Tactical Response clears it: uninstall the service, delete the folder, block the relay, change passwords for accounts used on `PVC-FD-02` (after-investigation section).

## Suggestions for the partner (optional)
- Worth considering a short heads-up to staff about downloading "invoice portal" files, since the installer's name looked like a Pinecrest portal (`kb:recognize-fake-help-desk-calls.md` has wording to adapt). Reason: we don't yet know how the file reached the PC.
- Worth considering a way to block or alert on unapproved remote-access tools on Pinecrest PCs, since this one ran as LocalSystem from a user download.

## Don't say
- That no data was taken, or that the intruder has gone. The logs can't show either.
- That we will isolate, or won't isolate. That is Tactical Response's decision.
- Any resolution time.
- How the installer got there, or that Tasha knowingly ran it. We don't know.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported.
- Their answer on "is this your tool?" and how the installer arrived.
- Next update due by 2026-12-14T19:05:00Z.
