# Handoff note: T-006

| Field | Value |
| --- | --- |
| Status | Waiting on SOC removal of persistence from `NFB-LT-03`; partner updates drafted, not sent |
| Severity / owner | Medium / SOC Support |
| Last partner contact | 2026-12-31T13:20:00Z, by email (Jim Whelan, Account manager, Clearpath IT Solutions) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, handoff (no call brief: Medium) |
| Next check | Matrix next_check is "next business day": 2027-01-01T13:20:00Z. New Year's Day is a holiday, so the analyst should confirm whether that date or Monday 2027-01-04 applies. Reply to the partner is due the same business day (2026-12-31). |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Review and send the two partner updates (replying to the same-day window) | SOC Support analyst | Today, 2026-12-31 |
| Confirm the task exists: `Get-ScheduledTask -TaskName "\OneDriveSyncHelper"`; then `Unregister-ScheduledTask -TaskName "\OneDriveSyncHelper" -Confirm:$false`; then delete `C:\Users\diane.prescott\AppData\Local\Temp\upd.dll` (kb:release-host-isolation.md step 3; run through the agent) | SOC Support (analyst to confirm the agent can do this) | Today |
| Check startup entries and new services (7045) on `NFB-LT-03`, as the KB asks; the logs we reviewed show no 7045 | SOC Support | Today |
| After removal, confirm no `rundll32.exe` launch and no 5157 to `203.0.113.60` for more than one hour (the task fired at :47 past each hour; last seen 2026-12-31T12:47:52Z) | SOC Support | After removal |
| Release isolation from the SOC console once checks are clean; watch the host for new detections for the next day | SOC Support | After clean check |
| Keep Diane working from another computer or Microsoft 365 on the web; tell staff not to open `Q4_Accruals_Final.xlsm` | Partner (Clearpath) | Now |
| Reset Diane's password | Partner (Clearpath technician) | Today |
| Offer the call to Jim and Diane's controller | SOC Support | Offered in the update |

## What the next shift should check first
1. `windows_security` on `NFB-LT-03` from 2026-12-31T12:47:58Z onward: any 4688 `rundll32.exe ... upd.dll,Start` or 5157 to `203.0.113.60` after the removal time. An allowed 5156 means the host is not contained: re-triage as High or Critical.
2. `entra_signins` for `diane.prescott` and for `203.0.113.60`: any new sign-in.

## Risks
- If the host is released before the task and `upd.dll` are removed, the malware can connect out again.
- Two connections to `203.0.113.60` were allowed before isolation, and what was exchanged is unknown.
- Other staff may have received the same attachment; no mail source was available.
- The partner is upset and has not been called. Expectations about a release time must not be set.

## Suggestions offered to the partner
None yet. Worth considering, with reasons from this incident, for the call: a check for other recipients of `Q4_Accruals_Final.xlsm` (the file arrived as an Outlook attachment); blocking macros in files that arrive by email (a macro started the PowerShell). Neither is a step in the updates.

## Not in the KB
- Searching other mailboxes for the attachment (a suggestion, not a step in the updates).
- Blocking macros from email attachments (suggestion only).
- The KB's persistence-removal wording says "the SOC removes it": confirm that SOC Support itself can run it before the update's "we'll remove" wording goes out.
