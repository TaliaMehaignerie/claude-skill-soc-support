# Call-prep brief: T-006

**Call:** Jim Whelan, Account manager, Clearpath IT Solutions  ·  **Severity:** High  ·  **Call is:** recommended (partner is upset; becomes required if the written update isn't acknowledged by 2026-12-31T17:20:00Z)

## Purpose
Jim is upset about the isolation and wants the laptop released this morning. We need to settle that and agree the steps that keep Diane working while the persistence is removed.

## The one thing they must agree to
Reset Diane's password and revoke her sessions now, from a clean device, and keep `NFB-LT-03` isolated until we confirm removal.

## Three key facts
1. A macro in `Q4_Accruals_Final.xlsm` started hidden PowerShell at 2:46 p.m. Eastern on Wednesday 30 December (19:46:51Z). It connected to `203.0.113.60`, a hosting address (Vltava Hosting, Prague), and we isolated the laptop at 2:49 p.m. (19:49Z).
2. A scheduled task, `\OneDriveSyncHelper`, relaunches `upd.dll` every hour. The latest launch was at 7:47 a.m. Eastern today (12:47:52Z), and its attempt to reach `203.0.113.60` was blocked.
3. In the sign-in logs we have, nothing shows a sign-in from `203.0.113.60`. Diane's sign-ins there come from Atlanta addresses.

## Likely questions
| They may ask | Answer |
| --- | --- |
| Why isolate without calling us first? | We isolated about three minutes after the file opened, because PowerShell was already talking to an outside server. We aren't saying a call wasn't worth making. Acknowledge the impact: the accruals and the controller. Don't apologise for the isolation itself. |
| Can we just release it and let you clean it later? | No. The task would reconnect on its next hourly launch. We won't give a release time before removal is checked. |
| How long will removal take? | We can't give a time. Removal runs through our agent. After removal, we need more than an hour with no new launches and no blocked connections. |
| Did the attacker get anything? | Unknown. Two connections to `203.0.113.60` were allowed before isolation (19:47:03Z and 19:48:05Z). The logs don't show what was sent. Nothing we've reviewed shows a sign-in to Diane's account from that address. |
| How can Diane work meanwhile? | Reset her password and revoke sessions first. After that, she can use another computer or Microsoft 365 on the web (`release-host-isolation.md`). |
| Who else got the email? | Unknown. We have no mail logs on this ticket. Ask them to check. |

## Remediation steps to walk through
1. Reset Diane's password and revoke her sessions (`revoke-sessions-and-reset-password.md`), from a clean device. Reset in on-premises AD if the account syncs from there.
2. Diane works from another device or Microsoft 365 on the web (`release-host-isolation.md`).
3. Nobody opens `Q4_Accruals_Final.xlsm` on any device (SOC finding).
4. Leave the laptop isolated. Removal of `\OneDriveSyncHelper` and `upd.dll` through the agent, then check the logs for a full cycle (`release-host-isolation.md`).

## Suggestions for the partner (optional)
- Worth considering: searching mailboxes for the message that carried `Q4_Accruals_Final.xlsm`, to see who else received it. This incident shows the file arrived by email. Not in the KB: analyst to confirm.
- Worth considering: blocking macros in Office files that arrive by email. This incident began with a macro in an emailed attachment. Not in the KB: analyst to confirm.

## Don't say
- That nothing was taken, or that Diane's account wasn't touched. The logs we have show no sign of it, but we haven't proved it.
- That the laptop will be back by a particular time, or that another team has confirmed removal.
- That this was a false positive.

## Record afterward
- What they agreed to, and who does each step by when.
- Anything new they told us, marked as partner-reported.
- When the next update is due: 2026-12-31T17:20:00Z.
