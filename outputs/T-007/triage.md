# Triage record: T-007

| Field | Value |
| --- | --- |
| Category | `data_ingestion` |
| Severity | Low |
| Severity basis | Matrix Low criterion: "Missing or delayed log data with no security finding attached." Matrix example: "firewall syslog stopped after a config change". No modifier applies (no finance, executive or admin account is compromised, and the partner reports no money or data leaving). |
| Confidence | Medium: the firewall's own log directly shows a syslog port change immediately before the silence, but we have not confirmed that `tlarsen` is a Larchmont admin who meant to make the change, so an innocent explanation is likely but not confirmed. |
| Affected | `FHL-FW-01` (Fernhill Legal firewall syslog source). Other sources are not affected. |
| Attacker access now | Unknown, as of 2026-12-17T17:10:00Z (ticket created). The logs we reviewed show no sign of attacker activity, but the firewall's view from 2026-12-14T23:42:03Z onward is missing. |

## Summary
`FHL-FW-01` stopped delivering syslog at 2026-12-14T23:42:03Z. The firewall's last events show admin `tlarsen` logging in from `198.51.100.60` (Larchmont Systems' office network) and changing the syslog port from 514 to 5140 for collector `192.0.2.10`, which listens on UDP 514. Windows security and Entra sign-in logs kept arriving, so the client still has those views.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-14T23:37:53Z | Last ordinary traffic event from `FHL-FW-01` before the admin activity (internal `192.0.2.110` to `203.0.113.32`, `docs.casebridge.example.com`, accept). | log:firewall_syslog 2026-12-14T23:37:53Z |
| 2026-12-14T23:38:14Z | `Admin login successful` for user `tlarsen` from `198.51.100.60`, `ui=https`. | log:firewall_syslog 2026-12-14T23:38:14Z |
| 2026-12-14T23:41:58Z | `Object attribute configured`, `cfgpath="log.syslogd.setting"`, `cfgattr="port[514->5140]"`, `server=192.0.2.10`, `action=edit`, by `tlarsen` from `198.51.100.60`. | log:firewall_syslog 2026-12-14T23:41:58Z |
| 2026-12-14T23:42:03Z | `Syslog settings reloaded`. This is the last event received. | log:firewall_syslog 2026-12-14T23:42:03Z; ticket:soc_finding |
| 2026-12-15T23:45:00Z | Data-health notice: no syslog from `FHL-FW-01` for 24 hours; other sources reporting normally. SOC actions: none. | ticket:soc_finding |
| 2026-12-17T17:10:00Z | Partner says the logs stopped about three days ago and, as far as they know, nobody touched the firewall. They ask whether our collector is down and whether they are blind. | ticket:partner_message |
| (lookup) | `198.51.100.60`: AS65541, Larchmont Systems, tag `business`, "Office network of the MSP Larchmont Systems" (Portland, Oregon). | ip_intel |
| (lookup) | `192.0.2.10`: AS65542, "Managed SIEM collector", tag `hosting`, "Syslog collector for this client's managed SIEM; listens on UDP 514." | ip_intel |
| 2026-12-17T16:19:58Z | Windows security events from client workstations still arriving after the gap began (latest seen in the queries run). | log:windows_security 2026-12-17T16:19:58Z |
| 2026-12-17T16:38:42Z | Entra sign-ins from client users still arriving (latest seen in the queries run). | log:entra_signins 2026-12-17T16:38:42Z |
| 2026-12-15T16:41:34Z | One `4625` bad-password failure for `theo.vasquez` on `FHL-WS-04`, the only `4625` after the gap began in the event IDs queried. Looks like ordinary activity; the client's workstation logs show similar single failures before the gap (for example `jonah.reid` on 2026-12-14T16:02:08Z). | log:windows_security |

## Beyond the SOC report
The SOC finding only said the source went silent. The firewall's own log explains it: an admin login and a syslog port change in the four minutes before the last event. The change came from Larchmont Systems' office network, which does not match the partner's belief that nobody touched the firewall.

## Ruled out
- The logs we have show no sign that the collector `192.0.2.10` is down. The note on its address says it listens on UDP 514, and the firewall is now configured for port 5140. We have not seen packets or collector health data either way.
- The logs we have show no activity by `tlarsen` or from `198.51.100.60` in the Entra sign-in or Windows security logs.
- For the Windows security events with IDs `4625`, `4672`, `4720`, `4728`, `4732`, `4719`, `1102`, `7045` and `4740` between 2026-12-14T23:42:00Z and the ticket time, the only match was the single `4625` noted above.

## Unknown
- Whether `tlarsen` is a Larchmont admin and whether the change was intended. Larchmont can answer this.
- What the firewall logged between 2026-12-14T23:42:03Z and now. Those events are usually lost. We did not read all Windows process-creation events or all Entra sign-ins for the gap, so we cannot say the gap hides nothing.
- Whether the collector is receiving anything on port 5140. Product Support can check.
