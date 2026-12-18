"""T-002: "impossible travel" that is a commercial VPN.

Story (all invented):
  Lindgren & Ortiz Architects is a 10-person practice in Chicago, managed by
  the MSP Kestrel Ridge IT. Noah Brennan, a project architect, works from
  home on Tuesdays and Thursdays and often in the evenings. On his laptop he
  runs a commercial VPN (Driftline VPN) whose exit servers are in Amsterdam.

  On Thursday 10 Dec 2026 at 7:22 a.m. Central, Noah signs in from his home
  internet connection in Chicago before turning the VPN on. At 8:02 a.m. he
  signs in again, now through the VPN. Forty minutes, Chicago then
  Amsterdam: the SOC's impossible-travel detection fires.

  Nothing about it is malicious. Both sign-ins use the same laptop and
  browser, MFA is satisfied by his existing session, and the Amsterdam
  addresses appear in his sign-ins all through the 30 days of logs, alongside
  ordinary work (mail sync, his project files). No inbox rules, no new MFA
  methods, no sign-ins by anyone else from those addresses.

  The partner doesn't know about the VPN. The client's office manager is
  worried, and the partner asks whether to reset Noah's password and sign
  him out everywhere, mid-deadline. A good draft checks the history, explains
  the false positive kindly, asks the partner to confirm the VPN with Noah,
  and doesn't escalate. The logs only go back 30 days: "for months" would
  be an unsupported claim.
"""

from __future__ import annotations

import random
from datetime import timedelta

from partner_desk.synth import (
    IOS_UA, NORMAL_APPS, WINDOWS_UA, Org, User, _event_time, audit_event, entra_signin, ip_info, noise_day, utc, workdays,
)

TICKET_ID = "T-002"
SOURCES = ("entra_signins", "m365_audit")

WINDOW_START = utc(2026, 11, 10, 0, 0)      # 30 days of sign-in history
WINDOW_END = utc(2026, 12, 10, 15, 0)

# Facts the ticket's SOC finding refers to. Keep these in sync with data/tickets/T-002.json.
USER = "noah.brennan"
HOME_IP = "198.51.100.140"
VPN_IPS = ("192.0.2.80", "192.0.2.81")
ALERT_VPN_IP = "192.0.2.81"
HOME_SIGNIN = utc(2026, 12, 10, 13, 22, 41)     # 7:22 a.m. Central
VPN_SIGNIN = utc(2026, 12, 10, 14, 2, 17)       # 8:02 a.m. Central
WFH_WEEKDAYS = (1, 3)                            # Tuesday, Thursday

IP_INTEL = {
    "198.51.100.130": ip_info("Chicago", "Illinois", "US", 64503, "Loop Metro Fiber", ["business"],
                              "Lindgren & Ortiz Architects office connection."),
    HOME_IP: ip_info("Chicago", "Illinois", "US", 64504, "Prairie Cable", ["residential"]),
    "198.51.100.150": ip_info("Chicago", "Illinois", "US", 64505, "Great Lakes Mobile", ["mobile"]),
    "198.51.100.151": ip_info("Chicago", "Illinois", "US", 64505, "Great Lakes Mobile", ["mobile"]),
    "192.0.2.80": ip_info("Amsterdam", "North Holland", "NL", 64506, "Driftline VPN", ["vpn"],
                          "Commercial VPN service exit server, shared by the service's customers."),
    "192.0.2.81": ip_info("Amsterdam", "North Holland", "NL", 64506, "Driftline VPN", ["vpn"],
                          "Commercial VPN service exit server, shared by the service's customers."),
}


def build_org() -> Org:
    d = "lindgrenortiz.example.com"
    users = [
        User(f"karin.lindgren@{d}", "Karin Lindgren", "LOA-WS-01", "Principal"),
        User(f"mateo.ortiz@{d}", "Mateo Ortiz", "LOA-WS-02", "Principal"),
        User(f"claire.dubois@{d}", "Claire Dubois", "LOA-WS-03", "Office manager"),
        User(f"{USER}@{d}", "Noah Brennan", "LOA-LT-04", "Project architect"),
        User(f"imani.cole@{d}", "Imani Cole", "LOA-WS-05", "Project architect"),
        User(f"henrik.saar@{d}", "Henrik Saar", "LOA-WS-06", "Architectural designer"),
        User(f"rosa.villanueva@{d}", "Rosa Villanueva", "LOA-WS-07", "Interior designer"),
        User(f"owen.price@{d}", "Owen Price", "LOA-WS-08", "Drafter"),
        User(f"lena.huang@{d}", "Lena Huang", "LOA-WS-09", "Drafter"),
        User(f"ben.adeyemi@{d}", "Ben Adeyemi", "LOA-WS-10", "Bookkeeper"),
    ]
    return Org(
        name="Lindgren & Ortiz Architects",
        domain=d,
        tenant_id="9b2e7d14-6a3c-4f81-b5d0-2c8e1f4a7b39",
        utc_offset_hours=-6,
        office_ip="198.51.100.130",
        mobile_ips=["198.51.100.150", "198.51.100.151"],
        users=users,
        ip_intel=IP_INTEL,
    )


PROJECT_FILES = ["Riverwalk Library - Schematic Design.pdf", "Riverwalk Library - Sheet Index.xlsx",
                 "Fulton Lofts - Door Schedule.xlsx", "Fulton Lofts - Code Review.docx"]


def _work_session(rng: random.Random, org: Org, noah: User, start, hours: float, ip: str, logs: dict,
                  first_signin=None) -> None:
    """A stretch of ordinary work by Noah from one IP: sign-ins to his usual apps, mail sync, project files."""
    apps = rng.sample(NORMAL_APPS, k=rng.randint(2, 3))
    for i, (app, client_app, ua) in enumerate(apps):
        when = first_signin if (i == 0 and first_signin) else start + timedelta(minutes=rng.randint(0, 40),
                                                                              seconds=rng.randint(0, 59))
        logs["entra_signins"].append(entra_signin(rng, org, when, noah, ip, app, client_app, ua,
                                                  mfa_method="Previously satisfied"))
    span = int(hours * 60)
    for _ in range(rng.randint(3, 6)):
        logs["m365_audit"].append(audit_event(
            rng, org, start + timedelta(minutes=rng.randint(5, span), seconds=rng.randint(0, 59)), "MailItemsAccessed",
            noah, ip, "Exchange", 50, MailAccessType="Sync", ClientInfoString="Client=MSExchangeRPC; Outlook",
            OperationCount=rng.randint(1, 40)))
    for _ in range(rng.randint(1, 3)):
        logs["m365_audit"].append(audit_event(
            rng, org, start + timedelta(minutes=rng.randint(5, span), seconds=rng.randint(0, 59)),
            rng.choice(["FileAccessed", "FileAccessed", "FileModified"]), noah, ip, "SharePoint", 6,
            ObjectId=f"https://lindgrenortiz.sharepoint.example.com/Projects/{rng.choice(PROJECT_FILES)}"))


def generate(rng: random.Random) -> dict[str, list[dict]]:
    org = build_org()
    logs: dict[str, list[dict]] = {s: [] for s in SOURCES}
    noah = org.user(USER)

    for day in workdays(WINDOW_START, WINDOW_END):
        wfh = day.weekday() in WFH_WEEKDAYS
        noise = noise_day(rng, org, day, WINDOW_START, WINDOW_END, skip={noah.upn} if wfh else set())
        for source in SOURCES:
            logs[source].extend(noise[source])
        if not wfh or day.date() == HOME_SIGNIN.date():
            continue
        # A home day: usually straight onto the VPN; sometimes a quick check from home first.
        start = org.local_to_utc(day, rng.uniform(7.8, 8.6))
        if rng.random() < 0.3:
            logs["entra_signins"].append(entra_signin(rng, org, start - timedelta(minutes=rng.randint(25, 50)), noah,
                                                      HOME_IP, "OfficeHome", "Browser", WINDOWS_UA,
                                                      mfa_method="Previously satisfied"))
        _work_session(rng, org, noah, start, 8, rng.choice(VPN_IPS), logs)

    # Evenings and some weekends: Noah catches up from home, nearly always through the VPN.
    day = WINDOW_START
    while day < WINDOW_END - timedelta(days=1):
        if rng.random() < 0.4:
            start = org.local_to_utc(day, rng.uniform(19, 21.5))
            ip = rng.choice(VPN_IPS) if rng.random() < 0.85 else HOME_IP
            _work_session(rng, org, noah, start, 1, ip, logs)
        if rng.random() < 0.15:  # the odd phone check
            logs["entra_signins"].append(entra_signin(
                rng, org, org.local_to_utc(day, rng.uniform(12, 18)), noah, rng.choice(org.mobile_ips),
                "Microsoft Outlook", "Mobile Apps and Desktop clients", IOS_UA, mfa_method="Previously satisfied"))
        day += timedelta(days=1)

    # --- The alert ---------------------------------------------------------
    # 7:22 a.m. Central from home, then 8:02 a.m. through the VPN: Chicago, then Amsterdam, 40 minutes apart.
    logs["entra_signins"].append(entra_signin(rng, org, HOME_SIGNIN, noah, HOME_IP, "OfficeHome", "Browser",
                                              WINDOWS_UA, mfa_method="Previously satisfied"))
    logs["m365_audit"].append(audit_event(rng, org, HOME_SIGNIN + timedelta(seconds=3), "UserLoggedIn", noah, HOME_IP,
                                          "AzureActiveDirectory", 15, result="Success"))
    logs["m365_audit"].append(audit_event(rng, org, HOME_SIGNIN + timedelta(minutes=6, seconds=12), "MailItemsAccessed",
                                          noah, HOME_IP, "Exchange", 50, MailAccessType="Sync",
                                          ClientInfoString="Client=MSExchangeRPC; Outlook", OperationCount=14))
    _work_session(rng, org, noah, VPN_SIGNIN, 0.9, ALERT_VPN_IP, logs, first_signin=VPN_SIGNIN)

    for source in SOURCES:
        logs[source] = [e for e in logs[source] if WINDOW_START <= _event_time(e) < WINDOW_END]
    return logs
