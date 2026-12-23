# Routing decision: T-006

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | optional (offer it: the partner is upset and a written reply may not settle it) |

## Why
This follows the `product_behavior` rule: the partner questions an isolation that affected their business, so SOC Support explains what was detected and why we acted, using the KB (`release-host-isolation.md`), and explains how the isolation is reversed. The logs show that the release must wait. The scheduled task `\OneDriveSyncHelper` is still on `NFB-LT-03` and has retried a connection to `203.0.113.60` hourly since isolation. Cleanup is something the partner can carry out themselves, which keeps this with SOC Support.

## What would change this route
- Partner asks for a manager, makes a formal complaint or threatens to leave: bring in Support Leadership (matrix `product_behavior` escalation). None of these is in the message so far.
- Any permitted (not blocked) outbound connection to `203.0.113.60` after isolation, a suspicious Entra sign-in for `diane.prescott`, or the same activity on another host: reclassify as `identity_and_endpoint_compromise` (Critical), route to Tactical Response, and a call becomes required.
- The partner cannot remove the task and file: ask Tactical Response for hands-on help.
- Repeated isolations like this one generating false-positive complaints would be feedback for Detection Engineering, but that does not apply here: this was a real detection.

## Escalation note
Not escalated.
