# Routing decision: T-006

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | recommended (High); also offered because the partner is upset |

## Why
This follows the `product_behavior` rule: the partner disputes an isolation, so SOC Support explains what was detected and why we acted, and explains how the isolation is reversed (KB: `release-host-isolation.md`). Severity is High, not the category's default Medium, because the logs show the malware's scheduled task `\OneDriveSyncHelper` still launching `upd.dll` hourly. Nothing in the logs we have shows endpoint-plus-identity compromise (no sign-in from `203.0.113.60`, no `diane.prescott` sign-in after 2026-12-30T14:38:16Z), so `identity_and_endpoint_compromise` doesn't apply. Support Leadership isn't triggered: the partner hasn't asked for a manager, made a formal complaint or threatened to leave. A call is "recommended", not "required": the "required" rule for High depends on the partner not acknowledging the written update within its window, which has not started.

## What would change this route
- A successful connection to `203.0.113.60`, or any sign-in from it or from another unfamiliar address for `diane.prescott` or other users → `identity_and_endpoint_compromise`: Critical, Tactical Response owns, SOC Support keeps comms and leads the call.
- Cleanup through the SOC agent can't remove the task and `upd.dll`, or the task or file reappears after removal → Tactical Response (hands-on endpoint response beyond partner-side steps).
- The same attachment found on other computers, or blocked connections to `203.0.113.60` from another host → Tactical Response.
- The partner asks for a manager, makes a formal complaint or threatens to leave → Support Leadership (matrix `product_behavior` escalation).

## Escalation note
Not escalated.
