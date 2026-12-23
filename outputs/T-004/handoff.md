# Handoff note: T-004

| Field | Value |
| --- | --- |
| Status | Waiting on partner remediation; escalation to Tactical Response drafted, not yet confirmed |
| Severity / owner | Critical / Tactical Response (SOC Support keeps comms and leads the call) |
| Last partner contact | 2026-12-15T16:30:00Z, by email (ticket created_at) |
| Drafts awaiting review | triage, routing, partner_update_technician, partner_update_owner, call_brief, handoff |
| Next check | 2026-12-15T17:30:00Z |

## Open actions
| Action | Owner | Due |
| --- | --- | --- |
| Send technician and owner updates after review | SOC Support | now (within 1 hour of 2026-12-15T16:30:00Z) |
| Escalate to Tactical Response with the triage timeline | SOC Support | now |
| Call Sean Gallagher (Ironwood) and get agreement on steps 1 and 2 | SOC Support | now |
| Revoke Alyssa Moreno's sessions, then reset the password | Partner (Ironwood) | now |
| Check payments and owner bank-detail changes since 2026-12-15T09:12:44Z, confirming by phone | Partner / Brightwater | now |
| Review MFA methods and Entra audit for **User registered security info** | Partner | today |
| Change saved Edge passwords on `BWP-LT-07` | Partner / Alyssa Moreno | today |
| Rebuild `BWP-LT-07` or follow Tactical Response's advice | Partner / Tactical Response | this week |
| Watch for sign-ins from `203.0.113.150` after the revoke | SOC Support | from the revoke, then at next check |

## What the next shift should check first
1. `entra_signins` for `alyssa.moreno@brightwaterpm.example.com` and for IP `203.0.113.150` after 2026-12-15T09:44:33Z: any success after the revoke means the session or a new credential still works.
2. Whether the partner has confirmed the revoke and reset, and whether Tactical Response has accepted the escalation.

## Risks
- The stolen session may still work until revoked, so downloads, mail searches or mailbox changes could continue.
- Payment fraud: the attacker took `Owner Payout Bank Details.xlsx` and searched for `wire`, `bank details` and `ACH`.
- Saved browser passwords may be exposed and used elsewhere if not changed.
- A password reset without a revoke leaves the session working.
- `BWP-LT-07` may still hold something else the partner's scan didn't show; the earlier ticket was closed.
- Only `203.0.113.120` was checked across other computers, so other hosts have not been fully reviewed.

## Suggestions offered to the partner
Conditional Access requiring a compliant device or token protection; phishing-resistant MFA for money-handling or admin accounts; a control on software installed from Downloads. These are in the call brief as offers. No response yet.

## Not in the KB
- Having Brightwater check payments and owner bank-detail changes by phone on a known number (partner and owner updates, call brief step 2).
- Controls on software installed from Downloads (call brief suggestion).
