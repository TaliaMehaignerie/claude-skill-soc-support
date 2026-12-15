"""T-001: business email compromise through MFA fatigue.

Story (all invented):
  Harbor Lane Accounting is a 9-person firm in Milwaukee, managed by the MSP
  Bluegate IT Services. Early on Tue 8 Dec 2026 an attacker who already has
  Jordan Reyes's password (accounts payable) sends repeated MFA push prompts
  from a hosting-provider IP. Because Authenticator uses number matching,
  blind approval isn't enough, so the attacker phones Jordan pretending to
  be the MSP's help desk and asks for the number on screen. Jordan reads it
  out and the sign-in succeeds (the ~5-minute gap before the approval is
  that call). The call itself is not in any log: only the partner's message
  reports it, so drafts must attribute it to the partner. Minutes later the
  attacker creates an inbox rule that forwards invoice and payment emails to
  an outside address, moves them to RSS Feeds and marks them read. The
  attacker reads mail that day and again overnight using the existing session.

Evidence lives in Entra sign-ins and the M365 audit log. The Windows logs
contain only ordinary activity: there is no endpoint compromise, and a good
triage should not claim one.
"""

from __future__ import annotations

import random
from datetime import timedelta

from partner_desk.synth import (
    Org, User, audit_event, entra_signin, ip_info, noise_day, utc, workdays,
)

TICKET_ID = "T-001"
SOURCES = ("entra_signins", "m365_audit", "windows_security")

WINDOW_START = utc(2026, 12, 7, 0, 0)
WINDOW_END = utc(2026, 12, 9, 16, 0)

# Facts the ticket's SOC finding refers to. Keep these in sync with data/tickets/T-001.json.
ATTACKER_IP = "203.0.113.45"
VICTIM = "jordan.reyes"
FORWARD_TO = "jr.ap.archive@mailstore.example.com"
RULE_NAME = ".."
RULE_KEYWORDS = "invoice;payment;remittance;wire;ACH;bank details"
FIRST_PROMPT = utc(2026, 12, 8, 12, 41, 7)
MFA_APPROVED = utc(2026, 12, 8, 13, 3, 52)
RULE_CREATED = utc(2026, 12, 8, 13, 11, 26)
SESSION_REUSE = utc(2026, 12, 9, 8, 15, 33)

ATTACKER_UA = "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"

IP_INTEL = {
    ATTACKER_IP: ip_info("Ashburn", "Virginia", "US", 64500, "Northvale Cloud Hosting", ["hosting"],
                         "Virtual server hosting provider. No prior sign-ins from this tenant."),
    "198.51.100.24": ip_info("Milwaukee", "Wisconsin", "US", 64501, "Lakeshore Fiber Business", ["business"],
                             "Harbor Lane Accounting office connection."),
    "198.51.100.77": ip_info("Milwaukee", "Wisconsin", "US", 64502, "Meridian Wireless", ["mobile"]),
    "198.51.100.78": ip_info("Milwaukee", "Wisconsin", "US", 64502, "Meridian Wireless", ["mobile"]),
}


def build_org() -> Org:
    d = "harborlane.example.com"
    users = [
        User(f"priya.natarajan@{d}", "Priya Natarajan", "HLA-WS-01", "Managing partner"),
        User(f"marcus.bell@{d}", "Marcus Bell", "HLA-WS-02", "CPA"),
        User(f"aiko.tanaka@{d}", "Aiko Tanaka", "HLA-WS-03", "CPA"),
        User(f"{VICTIM}@{d}", "Jordan Reyes", "HLA-WS-04", "Accounts payable"),
        User(f"sam.kowalski@{d}", "Sam Kowalski", "HLA-WS-05", "Bookkeeper"),
        User(f"elena.marsh@{d}", "Elena Marsh", "HLA-WS-06", "Office manager"),
        User(f"luis.ferreira@{d}", "Luis Ferreira", "HLA-WS-07", "Staff accountant"),
        User(f"grace.odum@{d}", "Grace Odum", "HLA-WS-08", "Administrative assistant"),
        User(f"tomas.lindqvist@{d}", "Tomas Lindqvist", "HLA-WS-09", "Tax associate"),
    ]
    return Org(
        name="Harbor Lane Accounting",
        domain=d,
        tenant_id="4f6c2a8e-1b3d-4e5f-9a7b-0c1d2e3f4a5b",
        utc_offset_hours=-6,
        office_ip="198.51.100.24",
        mobile_ips=["198.51.100.77", "198.51.100.78"],
        users=users,
        ip_intel=IP_INTEL,
    )


def generate(rng: random.Random) -> dict[str, list[dict]]:
    org = build_org()
    logs: dict[str, list[dict]] = {s: [] for s in SOURCES}

    # Ordinary activity for everyone, every workday in the window.
    for day in workdays(WINDOW_START, WINDOW_END):
        for source, events in noise_day(rng, org, day, WINDOW_START, WINDOW_END).items():
            logs[source].extend(events)

    victim = org.user(VICTIM)

    # A harmless inbox rule by someone else: the model has to tell the two apart.
    elena = org.user("elena.marsh")
    logs["m365_audit"].append(audit_event(
        rng, org, utc(2026, 12, 7, 15, 22, 10), "New-InboxRule", elena, org.office_ip, "Exchange", 1,
        ObjectId=f"{elena.upn}\\Vendor newsletters",
        Parameters=[
            {"Name": "Name", "Value": "Vendor newsletters"},
            {"Name": "From", "Value": "news@officesupply.example.com"},
            {"Name": "MoveToFolder", "Value": "Newsletters"},
            {"Name": "StopProcessingRules", "Value": "True"},
        ]))

    # --- The attack -------------------------------------------------------
    # MFA fatigue: 11 denied or ignored push prompts over ~22 minutes, then an approval.
    when = FIRST_PROMPT
    for i in range(11):
        detail = rng.choice([
            "MFA denied; user did not respond to mobile app notification",
            "MFA denied; user did not respond to mobile app notification",
            "MFA denied; user declined the authentication",
        ])
        logs["entra_signins"].append(entra_signin(
            rng, org, when, victim, ATTACKER_IP, "OfficeHome", "Browser", ATTACKER_UA,
            error_code=500121, failure_reason="Authentication failed during strong authentication request.",
            additional_details=detail, conditional_access="failure", mfa_method="Mobile app notification"))
        when += timedelta(seconds=rng.randint(95, 125))
    logs["entra_signins"].append(entra_signin(
        rng, org, MFA_APPROVED, victim, ATTACKER_IP, "OfficeHome", "Browser", ATTACKER_UA,
        additional_details="MFA completed in Azure AD", mfa_method="Mobile app notification"))
    logs["m365_audit"].append(audit_event(
        rng, org, MFA_APPROVED + timedelta(seconds=4), "UserLoggedIn", victim, ATTACKER_IP,
        "AzureActiveDirectory", 15, result="Success"))

    # Attacker opens Outlook on the web and reads mail.
    logs["entra_signins"].append(entra_signin(
        rng, org, MFA_APPROVED + timedelta(minutes=2, seconds=11), victim, ATTACKER_IP, "One Outlook Web",
        "Browser", ATTACKER_UA, additional_details="MFA requirement satisfied by claim in the token",
        mfa_method="Previously satisfied"))
    for minutes in (4, 6, 31, 58):
        logs["m365_audit"].append(audit_event(
            rng, org, MFA_APPROVED + timedelta(minutes=minutes, seconds=rng.randint(0, 59)), "MailItemsAccessed",
            victim, ATTACKER_IP, "Exchange", 50, MailAccessType="Bind",
            ClientInfoString="Client=OWA;Action=ViaProxy", OperationCount=rng.randint(12, 60)))

    # The inbox rule.
    logs["m365_audit"].append(audit_event(
        rng, org, RULE_CREATED, "New-InboxRule", victim, ATTACKER_IP, "Exchange", 1,
        ObjectId=f"{victim.upn}\\{RULE_NAME}",
        Parameters=[
            {"Name": "Name", "Value": RULE_NAME},
            {"Name": "SubjectOrBodyContainsWords", "Value": RULE_KEYWORDS},
            {"Name": "ForwardTo", "Value": FORWARD_TO},
            {"Name": "MoveToFolder", "Value": "RSS Feeds"},
            {"Name": "MarkAsRead", "Value": "True"},
            {"Name": "StopProcessingRules", "Value": "True"},
        ]))

    # Overnight: the attacker comes back with the same session, no new MFA prompt.
    logs["entra_signins"].append(entra_signin(
        rng, org, SESSION_REUSE, victim, ATTACKER_IP, "One Outlook Web", "Browser", ATTACKER_UA,
        additional_details="MFA requirement satisfied by claim in the token", mfa_method="Previously satisfied"))
    for minutes in (1, 9, 22):
        logs["m365_audit"].append(audit_event(
            rng, org, SESSION_REUSE + timedelta(minutes=minutes, seconds=rng.randint(0, 59)), "MailItemsAccessed",
            victim, ATTACKER_IP, "Exchange", 50, MailAccessType="Bind",
            ClientInfoString="Client=OWA;Action=ViaProxy", OperationCount=rng.randint(5, 30)))

    return logs
