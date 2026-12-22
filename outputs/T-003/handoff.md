# Handoff note: T-003

| Field | Value |
| --- | --- |
| Status | Waiting on analyst review of drafts, escalation to Tactical Response, and partner reply on "is this your tool?" |
| Severity / owner | High / Tactical Response (SOC Support owns comms) |
| Last partner contact | 2026-12-14T15:05:00Z, ticket created_at by email (Derek Haas, Copperline) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-14T19:05:00Z (created_at plus 4 hours) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates | SOC Support | now |
| Escalate to Tactical Response with the full timeline and the partner's request not to isolate (and the business reason) | SOC Support | now, in parallel |
| Offer or hold the call | SOC Support | now; required if no acknowledgement by 2026-12-14T19:05:00Z |
| Say whether Copperline or a vendor deployed this ScreenConnect client | Partner | now |
| Ask the user how the installer arrived | Partner | now |
| Tell us what the front desk needs to keep working | Partner | now |
| Search other PCs for the service or relay | Partner | today |
| After Tactical Response clears it: uninstall, delete folder, block relay, change passwords for accounts used on `PVC-FD-02` | Partner | after Tactical Response says it's clear |
| Containment decision (isolation) | Tactical Response | to be set by them; we haven't promised anything |

## What the next shift should check first
1. Any `PVC-FD-02` events after 2026-12-14T14:31:29Z: new commands from `ScreenConnect.ClientService.exe`, or traffic to `203.0.113.88`. These show whether the access is still live.
2. Any 7045 for `ScreenConnect Client (5c1e8f2a9b7d4e60)` or traffic to `relay.helpdesk-portal.example.com` from other PCs.

## Risks
The service starts automatically as LocalSystem, so access could resume at any time. If the partner delays and the PC stays online, the intruder could go beyond the four recon commands seen. If a Microsoft 365 sign-in or a second PC turns up, severity becomes Critical. An early uninstall by the partner would destroy evidence.

## Suggestions offered to the partner
In the call brief only, none yet raised or answered: a staff heads-up about invoice-portal downloads; blocking or alerting on unapproved remote-access tools.

## Not in the KB
None. No KB article gives a command for searching other PCs; the draft names the service and relay and leaves the method to the partner. Analyst to confirm that is acceptable.
