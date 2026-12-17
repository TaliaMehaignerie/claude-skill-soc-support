# Routing decision: T-001

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required |

## Why
This follows the `business_email_compromise` rule: SOC Support owns it when the finding confirms the compromise and every remediation step is something the partner can do in Microsoft 365. Here the sign-in, the forwarding rule `..` and the return visit at 2026-12-09T08:15:33Z are all in the logs. The fixes (block sign-in, reset password, revoke sessions, review MFA methods, remove the rule, check mailbox forwarding) are Entra and Exchange Online steps for Bluegate IT Services. Critical severity makes the outbound call required, and Ryan Castillo has offered a call this morning.

## What would change this route
- Evidence of compromise on an endpoint, such as remote-access software on `HLA-WS-04` or another host, or a sign-in token stolen from a workstation: move to `identity_and_endpoint_compromise` and escalate to Tactical Response. The Windows logs we have show none today. Jordan's answer about whether the caller asked for remote access could change this.
- Bluegate cannot complete the steps in Microsoft 365, or the attacker keeps getting back in after sessions are revoked: escalate to Tactical Response.
- Sign-ins from `203.0.113.45` or `jr.ap.archive@mailstore.example.com` activity on any other mailbox: widen scope and reassess.

## Escalation note
Not escalated.
