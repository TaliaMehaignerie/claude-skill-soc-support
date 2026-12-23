# Routing decision: T-006

| Field | Value |
| --- | --- |
| Owner | SOC Support |
| Comms owner | SOC Support |
| Also notify | none required by the matrix (see "What would change this route" for Tactical Response) |
| Outbound call | recommended now (partner is upset, so we offer one); required if the partner has not acknowledged the written update by 2026-12-31T17:20:00Z |

## Why
This follows the `product_behavior` rule: the partner disputes an isolation, so SOC Support explains what was detected and why we acted, using `release-host-isolation.md`, and explains how the isolation is reversed. The severity is High, not the category's Medium default, because the logs show malware that executed on one host and a scheduled task that is still relaunching it (matrix High criterion "Malware executed but contained to one host"). The partner has not asked for a manager, made a formal complaint or threatened to leave, so Support Leadership is not needed.

## What would change this route
- Evidence of identity compromise (a successful sign-in for Diane from `203.0.113.60` or another unfamiliar source after 2026-12-30T19:46Z) → `identity_and_endpoint_compromise`, Critical, Tactical Response owns, SOC Support keeps comms and leads the call.
- A successful (event 5156) connection from `NFB-LT-03` after isolation, or the task running again after removal → Tactical Response (likely-active attacker access).
- Removal through the agent can't be done by SOC Support, or the host can't be cleaned → Tactical Response. The matrix does not say who runs agent-side removal: analyst to confirm.
- The partner asks for a manager, files a formal complaint or threatens to leave → Support Leadership.

## Escalation note
Not escalated.
