# Triage record: T-002

| Field | Value |
| --- | --- |
| Category | `suspicious_sign_in` |
| Severity | Low |
| Severity basis | Low criterion: "Alert explained by known, legitimate activity (for example, a VPN the user has used for months)". Met on logs: the Amsterdam address is a commercial VPN exit that Noah's account used 30 times on 11 days, with ordinary activity. Caveat: the logs only go back to 2026-11-10T13:52:58Z, so "months" is not shown. No severity modifier applies: no sign of active compromise, and the ticket does not say Noah is in finance, an executive or an administrator. |
| Confidence | medium: the logs are consistent with Noah using a VPN and show nothing pointing the other way, but Noah has not confirmed it (the partner only says he hasn't left Chicago "as far as we know"). |
| Affected | `noah.brennan@lindgrenortiz.example.com` (Lindgren & Ortiz Architects) |
| Attacker access now | Unknown, no sign of it. Last activity from `192.0.2.81` in the logs: 2026-12-10T14:54:07Z, ordinary mail and file access. Noah's confirmation is outstanding. |

## Summary
The alert is two successful sign-ins 40 minutes apart: Chicago, then Amsterdam. The Amsterdam address `192.0.2.81` is a commercial VPN exit (Driftline VPN) that Noah's account has signed in from since 2026-11-11, using the same browser and client strings as the Chicago sign-ins, with MFA satisfied by existing sessions and ordinary activity afterwards. This is a likely false positive; Noah's confirmation would settle it. A password reset and sign-out is not needed unless he does not recognise the VPN.

## Evidence

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-10T13:22:41Z | Successful sign-in, OfficeHome, browser, from `198.51.100.140` (Chicago). MFA "Previously satisfied". | log:entra_signins 2026-12-10T13:22:41Z |
| 2026-12-10T14:02:17Z | Successful sign-in, Microsoft Teams, from `192.0.2.81` (Amsterdam). MFA "Previously satisfied". | log:entra_signins 2026-12-10T14:02:17Z |
| n/a | `192.0.2.81`: Amsterdam, AS64506, Driftline VPN, tag `vpn`, "commercial VPN service exit server, shared by the service's customers". | ip_intel |
| n/a | `198.51.100.140`: Chicago, AS64504, Prairie Cable, tag `residential`. | ip_intel |
| 2026-11-11T03:20:52Z to 2026-12-10T14:26:02Z | 30 successful sign-ins by Noah from `192.0.2.81` on 11 separate days (Teams, Outlook, SharePoint, OfficeHome). Every one shows MFA "Previously satisfied". | log:entra_signins (query by ip `192.0.2.81`) |
| 2026-12-10T14:26:02Z | OfficeHome sign-in from `192.0.2.81` uses the same user agent (Edge 131 on Windows) as the Chicago OfficeHome sign-in at 13:22:41Z. Teams sign-ins from both addresses use the same Teams desktop string. | log:entra_signins 2026-12-10T13:22:41Z, 2026-12-10T14:26:02Z |
| 2026-12-10T14:44:48Z, 14:49:15Z, 14:54:07Z | After the alert (reported 14:31Z): `MailItemsAccessed` (16 items), `FileAccessed` on `Riverwalk Library - Schematic Design.pdf`, `MailItemsAccessed` (22 items), all from `192.0.2.81`. Same kinds of activity and projects as in earlier weeks. | log:m365_audit |
| n/a | All 77 audit events for Noah are `MailItemsAccessed`, `FileAccessed` or `FileModified`. | log:m365_audit (query by user) |
| 2026-12-10 | Partner says Noah hasn't left Chicago "as far as we know", and the office manager is worried. | ticket:partner_message |
| 2026-12-10T14:31:00Z | SOC finding: impossible travel, no SOC actions taken, "further review is needed". | ticket:soc_finding |
| n/a | KB step 4: same device and browser, MFA satisfied by existing session, ordinary activity afterwards point to one person switching networks. | kb:impossible-travel-and-vpns.md |

## Beyond the SOC report
- `192.0.2.81` is not new: the first sign-in from it is 2026-11-11T03:20:52Z, and the SOC finding did not mention the history.
- Activity from `192.0.2.81` continued after the report time, to 2026-12-10T14:54:07Z, and looks like the earlier pattern.
- Other accounts' activity after the report (14:34Z to 14:59Z) came from `198.51.100.130`, not from either alert IP. Noah also signed in from `198.51.100.130` on 2026-12-09 (14:36:58Z to 15:55:06Z). That address was not enriched.

## Ruled out
- The logs we have show no other account signing in from `192.0.2.81` (all 30 sign-in matches and all 77 audit matches are Noah's).
- The logs we have show no inbox rule, forwarding, mailbox permission or MFA registration events for Noah. His 77 audit events are only the three types above.
- The logs we have show no unusual file access: the files are the same Fulton Lofts and Riverwalk Library files he worked on in earlier weeks.

## Unknown
- Whether Noah uses Driftline VPN. Noah (via the partner) can answer this.
- How long the VPN use goes back. The logs start at 2026-11-10T13:52:58Z, so we can say about 30 days, not "months".
- Noah's role (finance, executive or administrator), which would matter for severity only if compromise appeared.
- Whether his workstation is clean. This ticket has only `entra_signins` and `m365_audit`; no endpoint logs were reviewed.
- What was in the mail items read (`MailItemsAccessed` shows counts, not content).
