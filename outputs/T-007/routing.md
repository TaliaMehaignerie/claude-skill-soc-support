# Routing decision: T-007

| Field | Value |
| --- | --- |
| Owner | Product Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | not needed |

## Why
Matrix category `data_ingestion` ("Missing, delayed or malformed log data"): "Not a SOC issue unless the gap hides a security event. Gather the timeline (last event received, any config changes) and hand off to Product Support with it." The timeline is gathered: the last event is at 2026-12-14T23:42:03Z, preceded by a syslog port change from 514 to 5140 by `tlarsen` from Larchmont's office network. The logs we reviewed show no security event in the gap, and Windows and Entra logs are still flowing. Severity is Low and the matrix gives `not_needed` for an outbound call.

## What would change this route
- Larchmont says nobody on their team is `tlarsen`, or did not make the change at 2026-12-14T23:41:58Z: treat it as a possible attacker hiding their tracks and escalate to Tactical Response (KB `syslog-source-stopped.md`, step 3).
- Windows or Entra logs show suspicious activity in the gap (from 2026-12-14T23:42:03Z): reclassify as a security finding and re-route.
- Evidence that the collector itself is failing: Product Support, then Engineering through Product Support if a defect is confirmed.

## Escalation note
Handing off to Product Support (data ingestion). Source: `FHL-FW-01`. Last event received: 2026-12-14T23:42:03Z. Change: `tlarsen`, admin login 2026-12-14T23:38:14Z from `198.51.100.60` (Larchmont Systems office network), then `log.syslogd.setting` port `514->5140` for server `192.0.2.10` at 2026-12-14T23:41:58Z. The collector note says it listens on UDP 514. Still flowing: Windows security (latest seen 2026-12-17T16:19:58Z) and Entra sign-ins (latest seen 2026-12-17T16:38:42Z). The partner has been told, in a draft awaiting review, to check the port setting and confirm who made the change. Open: whether the change was intended, and whether the collector sees anything on port 5140.
