# Handoff note: T-003

| Field | Value |
| --- | --- |
| Status | Escalated to Tactical Response; waiting on partner's answer to "is this your tool?" |
| Severity / owner | High / Tactical Response (SOC Support owns comms) |
| Last partner contact | 2026-12-14T15:05:00Z, email (partner's message; our reply is a draft, not yet sent) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-14T19:05:00Z (ticket created_at plus 4 hours) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Send the reviewed technician update; pass the owner update to Derek for the client | SOC Support | now |
| Escalate to Tactical Response with the timeline and the partner's isolation request and reason | SOC Support | now, in parallel |
| Decide on isolation or other containment of `PVC-FD-02` and tell SOC Support | Tactical Response | not yet confirmed by them |
| Confirm whether `ScreenConnect Client (5c1e8f2a9b7d4e60)` is Copperline's or a vendor's | Partner | now |
| Ask Tasha how the installer arrived | Partner | now |
| Check other Pinecrest computers for the service or relay | Partner | today |
| Call Derek if the written update isn't acknowledged by the next check (call becomes required, per matrix) | SOC Support | 2026-12-14T19:05:00Z |
| Uninstall service, delete program folder, block relay, change passwords for accounts used on the PC | Partner, after Tactical Response's review | not before they've looked |

## What the next shift should check first
1. Query `windows_security` and `windows_system` for `PVC-FD-02` after 2026-12-14T14:31:29Z: further commands from `ScreenConnect.ClientService.exe`, new accounts, scheduled tasks or services, and any `ScreenConnect` service on other hosts.
2. Has the partner answered "is this your tool?" and has Tactical Response decided on isolation?

## Risks
- The service auto-starts as `LocalSystem`, so access could resume at any moment while it stays installed.
- Uninstalling too early destroys evidence (KB caveat).
- Isolation is unresolved and the partner is under business pressure.
- We don't know what the intruder saw or took, or whether a password was captured.

## Suggestions offered to the partner
Staff warning about invoice-style downloads; a shared list of approved remote tools. Raised in the call brief as offers; no response yet.

## Not in the KB
None of the steps in the updates fall outside the KB. The KB gives no command for checking other computers, so the updates give none; the analyst may want to add one. The call brief's staff-warning suggestion borrows from `recognize-fake-help-desk-calls.md`, but nothing in this ticket shows a phone call was involved.
