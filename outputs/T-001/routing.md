# Routing decision: T-001

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required (severity is Critical) |

## Why
This follows the `business_email_compromise` rule: SOC Support owns it when the SOC finding confirms the compromise and every remediation step can be done by the partner in Microsoft 365. Here the logs confirm the compromise (MFA-fatigue sign-in, rule `..`, return visit at 2026-12-09T08:15:33Z). The steps are all partner-side: block sign-in, reset the password, revoke sessions, remove the rule, check forwarding and MFA methods. The Windows logs we have show no sign of endpoint compromise.

## What would change this route
- Evidence of compromise on `HLA-WS-04` or any other computer (an infostealer, a remote-access tool, or a session token stolen from a device) would make this `identity_and_endpoint_compromise`, owned by Tactical Response, with SOC Support keeping partner communication and leading the call.
- The partner being unable to complete the Microsoft 365 steps, or a sign-in from `203.0.113.45` after sessions are revoked and the password reset, would also send it to Tactical Response.
- Attacker activity found in other mailboxes stays under this category but widens the scope; flag it to the shift lead.

## Escalation note
Not escalated.
