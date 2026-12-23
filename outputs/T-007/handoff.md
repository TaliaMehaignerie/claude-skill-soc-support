# Handoff note: T-007

| Field | Value |
| --- | --- |
| Status | Waiting on partner: check of the syslog port and confirmation of who `tlarsen` is |
| Severity / owner | Low / Product Support (SOC Support keeps partner comms) |
| Last partner contact | 2026-12-17T17:10:00Z, portal (the partner's message; nothing sent from us yet) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff. No call brief: severity is Low. |
| Next check | 2026-12-21T17:10:00Z (created_at plus 2 business days) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates | SOC Support | Partner update due within 1 business day: 2026-12-18T17:10:00Z |
| Hand the timeline to Product Support (source `FHL-FW-01`, last event `2026-12-14T23:42:03Z`, `port[514->5140]` change by `tlarsen` from `198.51.100.60` at `2026-12-14T23:41:58Z`, other sources still flowing) | SOC Support | Today |
| Check the syslog port on `FHL-FW-01`; set it to what the collector expects | Partner (Larchmont Systems) | Today |
| Say who `tlarsen` is and whether the change was planned | Partner (Larchmont Systems) | Today |
| Tell us when firewall events reappear | Partner (Larchmont Systems) | After the port is fixed |

## What the next shift should check first
1. Whether the partner has said who `tlarsen` is. If it wasn't their team, re-route to Tactical Response (see routing draft).
2. Query `firewall_syslog` for `FHL-FW-01` after `2026-12-14T23:42:03Z` to see whether events have resumed.

## Risks
- If `tlarsen` is not a Larchmont admin, the change could have been made to hide activity (KB: `syslog-source-stopped.md`). The IP enriches as Larchmont's office, so we don't expect this, but the partner's answer decides it.
- Firewall events from the gap are usually lost. If the partner can't fix the port, the firewall view stays missing.
- We reviewed the Windows security log only by filtered event IDs and a partial sample of process events, so the "no sign of attacker activity" statement is limited to that.

## Suggestions offered to the partner
None.

## Not in the KB
- Telling the partner to set the port to 514 specifically: the KB says set it back to "what the collector expects", and we don't know the collector's port. The drafts word it as conditional. Analyst to confirm.
- Passing the timeline to Product Support is in the KB and matrix, but no Product Support confirmation exists yet; the drafts don't promise any action from them.
