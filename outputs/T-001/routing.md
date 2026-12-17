# Routing decision: T-001

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required (Critical) |

## Why
This follows the `business_email_compromise` rule. SOC Support owns it when the SOC finding confirms the compromise and every remediation step is something the partner can do in Microsoft 365. Here the compromise is confirmed by the logs: a successful sign-in after repeated MFA prompts, the forwarding rule `..`, and a return visit at 2026-12-09T08:15:33Z. Every step (revoke sessions, reset password, remove the rule, review MFA methods, run a message trace) is something Bluegate can do in the Entra admin center and Exchange Online. The logs we have show no sign of endpoint compromise.

## What would change this route
- Evidence of compromise on an endpoint as well as the identity, for example a remote-access tool or malware on `HLA-WS-04`, or Jordan telling us the caller had them install software. That moves it to `identity_and_endpoint_compromise` and Tactical Response, with SOC Support keeping partner comms and leading the call.
- The partner cannot complete the steps, or the attacker signs in again after sessions are revoked and the password is reset.
- Sign-ins from `203.0.113.45` on other users' accounts, or other new forwarding rules. That would widen the scope, and we would reassess.

## Escalation note
Not escalated.
