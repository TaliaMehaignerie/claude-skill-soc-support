# Routing decision: T-002

| Field | Value |
| --- | --- |
| Owner | Resolve in SOC Support |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | not needed |

## Why
This follows the `suspicious_sign_in` rule: check IP intelligence and the user's history first, and if the source is a VPN or a location the user has a history with, treat it as a likely false positive (Low), explain kindly and suggest a named location. `192.0.2.81` is tagged `vpn` (Driftline VPN), Noah's account signed in from it 30 times on 11 days since 2026-11-11, and the audit log is quiet. Low means no outbound call; the partner's question is answered in writing.

## What would change this route
- Noah says he doesn't use a VPN or doesn't recognise the sign-ins: reclassify as business email compromise or identity compromise (the category rule), re-rate severity from the evidence, and send the revoke and reset steps.
- Any new inbox rule, forwarding, MFA registration or other mailbox change for Noah, or another account signing in from `192.0.2.81`: same reclassification.
- Evidence of compromise on Noah's workstation as well as his identity: Tactical Response.
- The same VPN alert recurring after the partner has dealt with it: feedback to Detection Engineering (the category's `feedback_to`), after the partner's ticket is handled.

## Escalation note
Not escalated.
