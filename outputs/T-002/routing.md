# Routing decision: T-002

| Field | Value |
| --- | --- |
| Owner | Resolve in SOC Support |
| Comms owner | SOC Support |
| Also notify | none now |
| Outbound call | not needed (Low) |

## Why
This follows the `suspicious_sign_in` rule: check IP intelligence and the user's history first, and if the source is a VPN the user has a history with, treat it as a likely false positive (Low), explain kindly, and suggest a named location. `192.0.2.81` is a Driftline VPN exit server, and Noah signed in from two Driftline addresses 66 times over the 31 days the logs cover. The audit log shows no inbox rules, forwarding or MFA changes. SOC Support owns it and can give the partner everything they need to carry out. The matrix's named-location suggestion does not apply as written: the KB (`impossible-travel-and-vpns.md`) says not to trust a commercial VPN's shared addresses, so the suggestion is a company VPN with dedicated addresses instead.

## What would change this route
- Noah says he doesn't use Driftline VPN, or the partner can't reach him and anything else looks wrong: reclassify as business email compromise (default Critical, still SOC Support-owned if every step is something the partner can do in Microsoft 365) or identity compromise.
- The audit log shows a new inbox rule, forwarding, mailbox permission change or MFA registration for Noah: reclassify as business email compromise.
- Evidence of endpoint compromise on Noah's computer (for example an infostealer): `identity_and_endpoint_compromise`, owner Tactical Response.
- Another user signs in from `192.0.2.80` or `192.0.2.81`, or Noah signs in from a hosting-tagged address: re-review.
- Feedback to Detection Engineering (matrix `feedback_to`) is sent after the partner's ticket is handled, not before. The same Chicago-then-Amsterdam alert pattern recurs for this user.

## Escalation note
Not escalated.
