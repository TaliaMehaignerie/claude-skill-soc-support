# Routing decision: T-004

| Field | Value |
| --- | --- |
| Owner | Tactical Response |
| Comms owner | SOC Support |
| Also notify | none |
| Outbound call | required |

## Why
The matrix rule for `identity_and_endpoint_compromise` is to escalate to Tactical Response with the full evidence timeline, with SOC Support keeping partner communication and leading the call. This ticket fits: an infostealer ran on `BWP-LT-07` on 2026-12-10, and the stolen session was used from `203.0.113.150` on 2026-12-15, so the compromise spans an endpoint and an identity. Severity is Critical, so the call is required.

## What would change this route
- Evidence that the stolen session was never reused (the same-session-ID link failing) would drop the identity half, and the ticket would move to `suspicious_sign_in` handling with lower severity. The logs we have do not point this way.
- If the partner revokes sessions, rebuilds the laptop and Tactical Response confirms there is nothing more to investigate, ownership could return to SOC Support for closure.
- Inbox rules, forwarding or new MFA methods found later would add business email compromise handling, but would not change the owner.

## Escalation note
**Summary:** Infostealer `nvhelper.exe` on `BWP-LT-07` (user `alyssa.moreno@brightwaterpm.example.com`) on 2026-12-10, then reuse of the session `cd5c7b51-96d6-4fff-93a9-7367d32b0fb2` from `203.0.113.150` on 2026-12-15.

**Key evidence:**
- 2026-12-10T15:38:12Z: Alyssa's MFA sign-in creates the session.
- 2026-12-10T15:41:05Z to 15:41:48Z: `PDFPro_Setup_2026.exe` runs, starts `nvhelper.exe`, which runs PowerShell to zip the Edge `Cookies` and `Login Data` files into `e5.zip`, then connects to `203.0.113.120` (Northvale Cloud Hosting).
- 2026-12-10T15:58:00Z: SOC agent quarantines `nvhelper.exe`. The partner closed the ticket after a clean scan.
- 2026-12-15T09:12:44Z to 09:44:33Z: session used from `203.0.113.150` (residential, Aurora) with no MFA prompt; 38 files downloaded (including `Owner Payout Bank Details.xlsx`); mailbox searched for `wire`, `bank details`, `ACH`; 17 mail items accessed.

**What the partner has been told (draft, not yet sent):** the alerts are connected; revoke sessions and reset the password now; check any payment or bank-detail requests since 2:12 a.m. Mountain on 2026-12-15; review MFA methods; change saved browser passwords; rebuild or follow Tactical Response's advice on the laptop. Nothing has been promised on Tactical Response's behalf.

**Still open:** whether `e5.zip` left the laptop and whether saved passwords were taken; whether the session is still live; whether other computers are affected (only the `203.0.113.120` check was done across hosts); whether a rebuild is needed or other laptop action.
