# Triage record: T-007

| Field | Value |
| --- | --- |
| Category | `data_ingestion` |
| Severity | Low |
| Severity basis | Matrix Low criterion "Missing or delayed log data with no security finding attached" (matrix example: "firewall syslog stopped after a config change"). No modifier applies. |
| Confidence | Medium: the logs directly show the syslog port change followed by the last event, but we haven't confirmed who `tlarsen` is or that the change was planned (partner says nobody touched the firewall). |
| Affected | `FHL-FW-01` (firewall syslog source) for Fernhill Legal. No user or mailbox affected. |
| Attacker access now | Unknown for the firewall itself (the change was made by `tlarsen`, not yet confirmed as a Larchmont admin). No sign of attacker access in the other sources we reviewed, as of 2026-12-17T16:52:55Z. |

## Summary
`FHL-FW-01` stopped reaching the SIEM after an admin login by `tlarsen` from `198.51.100.60` changed the syslog port from 514 to 5140. The last event received was the "Syslog settings reloaded" entry at 2026-12-14T23:42:03Z. Windows security and Entra sign-in logs for Fernhill Legal kept arriving, so the client is missing one view, not all monitoring. The partner says nobody touched the firewall; the logs show an admin change from an address that is Larchmont Systems' office network.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-14T23:38:14Z | `Admin login successful` on `FHL-FW-01`, user `tlarsen`, from `198.51.100.60`, `ui=https` | log:firewall_syslog 2026-12-14T23:38:14Z |
| 2026-12-14T23:41:58Z | `Object attribute configured`, `cfgpath="log.syslogd.setting"`, `cfgattr="port[514->5140]"`, `server=192.0.2.10`, `action=edit`, by `tlarsen` from `198.51.100.60` | log:firewall_syslog 2026-12-14T23:41:58Z |
| 2026-12-14T23:42:03Z | `Syslog settings reloaded`. Last event received from `FHL-FW-01`. | log:firewall_syslog 2026-12-14T23:42:03Z |
| 2026-12-15T23:45:00Z | Data-health notice: no syslog events for 24 hours; other Fernhill Legal sources reporting normally. SOC actions: none. | ticket:soc_finding |
| 2026-12-17T17:10:00Z | Partner asks whether the collector is down and whether they are blind; says nobody has touched the firewall as far as they know. | ticket:partner_message |
| n/a | `198.51.100.60` is the office network of Larchmont Systems (AS65541, Portland), tagged `business`. | ip_intel |
| 2026-12-14T23:42:04Z to 2026-12-15T23:59:59Z | 35 Entra sign-ins, all error code 0, from `198.51.100.120` (Fernhill Legal office connection) and `198.51.100.121` (mobile network, Cascade Mobile). | log:entra_signins, ip_intel |
| 2026-12-17T16:38:42Z | Entra sign-ins still arriving (latest one seen). | log:entra_signins 2026-12-17T16:38:42Z |
| 2026-12-17T16:52:55Z | Windows security events still arriving (latest seen: `4688` on `FHL-WS-02`). | log:windows_security 2026-12-17T16:52:55Z |
| 2026-12-15T16:41:34Z | One `4625` failed logon for `theo.vasquez` on `FHL-WS-04` (bad password); a successful `4624` for `theo.vasquez` on `FHL-WS-04` appears at 2026-12-17T16:51:12Z. | log:windows_security |
| n/a | KB: an admin login followed by a logging-settings change right before silence usually explains it. From the partner's own network by a known admin, it is most likely a routine change gone wrong; from an unknown IP, or one that switched logging off, treat it as a security finding. | kb:syslog-source-stopped.md |

## Beyond the SOC report
The SOC finding only said the source went silent. The firewall's own log shows the cause: the `tlarsen` login and the syslog port change in the five minutes before the last event. The change moved the port; it did not switch logging off, and the server address `192.0.2.10` is unchanged in the log entry.

## Ruled out
- The logs we have show no sign that the collector went down. We have not queried the collector itself.
- After the gap began, the Windows security events we filtered for (`4625`, `4672`, `4720`, `4732`, `7045`, `1102`) show only the one failed logon above, with no sign of a password attack, new accounts, new services or log clearing.
- The 35 Entra sign-ins from 2026-12-14T23:42:04Z to 2026-12-15T23:59:59Z were all successful from two addresses that enrich as the client's office connection and a mobile network, with no unfamiliar source among them.
- `198.51.100.60` appears in no Entra or Windows security event we queried.

## Unknown
- Who `tlarsen` is, and whether the change was planned. The partner would know; their answer decides the route.
- What port the collector listens on. Whether 5140 is wrong depends on that.
- What the firewall logged during the gap. Per the KB, events logged during a gap are usually lost, so we can't say whether the firewall saw anything of security interest. We reviewed the Windows security log only by filtered event IDs and a partial sample of process-creation events, not every event.
