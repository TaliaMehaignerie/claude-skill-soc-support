# Routing decision: T-007

| Field | Value |
| --- | --- |
| Owner | Product Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | not needed |

## Why
This follows the matrix rule for `data_ingestion`: "Not a SOC issue unless the gap hides a security event. Gather the timeline (last event received, any config changes) and hand off to Product Support with it." The timeline is: last event `2026-12-14T23:42:03Z`, preceded by a `tlarsen` admin login and a syslog port change from 514 to 5140. Severity is Low (missing log data with no security finding attached), and the matrix gives "not needed" for a call at Low.

## What would change this route
- The partner says nobody at Larchmont Systems made the `tlarsen` change, or `tlarsen` is not a known admin account. The KB treats a change by an unknown actor as a possible attempt to hide tracks, so we would treat it as a security finding and escalate to Tactical Response.
- Evidence in the other sources, or from the firewall once logging resumes, of attacker activity during the gap. The sources we reviewed show none so far.
- Events still missing after the port matches what the collector expects. That would point at the collector or the integration, which is Product Support's area and, if a defect is confirmed, Engineering via Product Support.

## Escalation note
Not escalated to Tactical Response. Handoff to Product Support with: source `FHL-FW-01`; last event `2026-12-14T23:42:03Z`; change `log.syslogd.setting` `port[514->5140]`, `server=192.0.2.10`, by `tlarsen` from `198.51.100.60` (Larchmont Systems office network) at `2026-12-14T23:41:58Z`; Windows security and Entra sign-in logs still flowing as of 2026-12-17T16:52:55Z and 2026-12-17T16:38:42Z. Product Support has not confirmed any action.
