# Routing decision: T-001

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required |

## Why
This follows the matrix rule for `business_email_compromise`: SOC Support owns it when the SOC finding confirms the compromise and every remediation step is something the partner can do in Microsoft 365 (remove rule, revoke sessions, reset password, review MFA). The finding is confirmed in the logs: the MFA-fatigue sequence, the sign-in from hosting provider 203.0.113.45, the forwarding rule and a return visit at 2026-12-09T08:15:33Z. Every step is available to Bluegate in Entra and Exchange Online. The windows_security events we checked show no sign of compromise on HLA-WS-04. The call is required because severity is Critical.

## What would change this route
- Endpoint evidence of compromise on HLA-WS-04 or another host (for example a remote-access tool, malware, or a caller-directed install) → `identity_and_endpoint_compromise`, Tactical Response owns, SOC Support keeps comms and leads the call.
- Bluegate cannot complete the steps, or the attacker signs in again after sessions are revoked and the password is reset → Tactical Response.
- Evidence that other mailboxes were accessed or had rules created → same escalation.
- Jordan says they gave the caller remote access or installed something (partner to ask) → same escalation.

## Escalation note
Not escalated.
