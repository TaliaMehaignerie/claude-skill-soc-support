# Routing decision: T-001

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required |

## Why
This follows the matrix rule for `business_email_compromise`. SOC Support owns it when the SOC finding confirms the compromise and every remediation step can be done in Microsoft 365 (revoke sessions, reset password, remove rule, review MFA). The finding is confirmed in the logs, and the steps are all partner-side. Severity is Critical, so the matrix requires an outbound call, and the partner has offered one this morning.

## What would change this route
- Evidence of compromise on `HLA-WS-04` or another endpoint (for example, a remote-access tool or infostealer) would make it `identity_and_endpoint_compromise`, with Tactical Response as owner. The logs we have show none.
- Bluegate saying it cannot complete the Microsoft 365 steps, or `203.0.113.45` signing in again after sessions are revoked.
- Rule `..` or other attacker-created rules appearing on other mailboxes would widen scope and call for Tactical Response review.

## Escalation note
Not escalated.
