# Handoff note: T-007

| Field | Value |
| --- | --- |
| Status | Waiting on partner: set syslog port back and confirm who made the change |
| Severity / owner | Low / Product Support (comms: SOC Support) |
| Last partner contact | 2026-12-17T17:10:00Z, portal ticket created by Rachel Stein (no reply sent yet; drafts awaiting review) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff (no call brief: severity is Low) |
| Next check | 2026-12-21T17:10:00Z (ticket created_at plus 2 business days; Thursday 17 Dec to Monday 21 Dec) |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates | SOC Support | Within 1 business day of 2026-12-17T17:10:00Z |
| Pass the timeline to Product Support (source, last event 2026-12-14T23:42:03Z, `tlarsen` change from `198.51.100.60`, what's still flowing) | SOC Support | Now |
| Set the syslog port on `FHL-FW-01` back to 514 to match the collector | Partner (Larchmont) | Now |
| Confirm `tlarsen` is a Larchmont admin who made the change at 2026-12-14T23:41:58Z | Partner (Larchmont) | Now |
| Confirm firewall events are arriving again | Partner, then SOC Support | Today |
| Check whether the collector `192.0.2.10` sees traffic on 5140 | Product Support | Not committed; needs Product Support's confirmation |

## What the next shift should check first
1. Whether the partner confirmed `tlarsen`. A "no" or "don't know" changes the route: escalate to Tactical Response (matrix `data_ingestion` is "not a SOC issue unless the gap hides a security event"; KB `syslog-source-stopped.md` step 3).
2. Whether `firewall_syslog` for `FHL-FW-01` has events after 2026-12-14T23:42:03Z.

## Risks
- The firewall's events since 2026-12-14T23:42:03Z are probably lost, so a security event in that window would not show in firewall logs. Windows and Entra logs only partly cover it.
- Our checks of those sources were targeted (specific event IDs, `tlarsen`, `198.51.100.60`), not a full read of the gap.
- If the change was not authorized, the silence may have been intended to hide activity.
- The partner told us nobody had touched the firewall, yet the log shows an admin login from Larchmont's office network. Handle this as a question to their team, not a blame point.

## Suggestions offered to the partner
None in the drafts. Worth considering with Larchmont if asked: a change record when an admin edits logging settings, since a port change dropped the firewall's view of Fernhill Legal for about three days. Not yet raised.

## Not in the KB
- The exact firewall steps to set the syslog port back (the KB says only "setting the syslog port back to what the collector expects"). The drafts name the setting from the log but give no command. Analyst to confirm.
- The drafts say we are passing the timeline to Product Support (KB step 5). No Product Support confirmation of any action exists, and none is promised.
