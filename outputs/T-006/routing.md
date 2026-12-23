# Routing decision: T-006

| Field | Value |
| --- | --- |
| Owner | Resolve in SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | optional (offer: the partner is upset and a written reply may not settle it) |

## Why
Category `product_behavior`: the partner questions a SOC action (isolation) that affects their business. The rule says to explain what was detected and why the action was taken, using the KB, and how to reverse it. Owner and comms owner are both SOC Support, and the severity is Medium (contained, partner disputing an action). The KB (`release-host-isolation.md`) says the SOC removes persistence through its agent, so the work does not need partner-side steps on the laptop. The partner has not asked for a manager, made a formal complaint or threatened to leave, so Support Leadership is not brought in.

## What would change this route
- A successful (allowed, 5156) connection to `203.0.113.60` after isolation, or any sign-in from it, or a suspicious sign-in or mailbox change for Diane: reclassify as `identity_and_endpoint_compromise`, Critical, owner Tactical Response, SOC Support keeps comms and leads the call.
- The partner asks for a manager, makes a formal complaint or threatens to leave: bring in Support Leadership.
- SOC Support cannot remove the scheduled task through the agent: ask the team that can, with the evidence below.
- Detection Engineering feedback is not indicated by this ticket.

## Escalation note
Not escalated.
