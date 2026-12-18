"""T-004: infostealer on a laptop, then the stolen session replayed days later.

Story (all invented):
  Brightwater Property Management is a 12-person firm in Denver, managed by
  the MSP Ironwood Tech Services. On Thursday 10 Dec 2026 at 8:41 a.m.
  Mountain, Alyssa Moreno (accounting coordinator) runs a fake PDF tool,
  PDFPro_Setup_2026.exe, from her Downloads folder. It drops
  nvhelper.exe into AppData\\Roaming\\NvContainer, which zips Edge's
  Cookies and Login Data files and connects out to a hosting-provider IP.
  The SOC's endpoint alert quarantines nvhelper.exe 17 minutes later. The
  partner runs a full scan the next day, it comes back clean, and they
  close the ticket. Nobody revokes Alyssa's sessions or changes her
  passwords.

  The stealer had already taken her browser's session cookie. At 2:12 a.m.
  Mountain on Tuesday 15 Dec, someone uses it from a residential IP in
  Aurora, Colorado: the sign-in carries the same session ID as Alyssa's
  Edge session from 10 Dec, so no MFA prompt appears. In half an hour they
  download 38 files from the owner-statements and tenant-files libraries
  and search her mailbox for payment terms.

  The partner thinks the laptop is dealt with and asks whether the two are
  connected, since "her password is strong and she has MFA". Connecting
  them needs the Windows logs from five days earlier. The residential IP
  near Denver is a trap: it looks like home, but it has never been seen in
  this tenant, the browser differs, and Alyssa (per the partner) was
  asleep. Escalate to Tactical Response with the full timeline; SOC Support
  keeps communication and leads the call.
"""

from __future__ import annotations

import random
from datetime import timedelta

from partner_desk.synth import (
    WINDOWS_UA, Org, User, _event_time, audit_event, entra_signin, ip_info, new_id, noise_day, utc, windows_event,
    workdays,
)

TICKET_ID = "T-004"
SOURCES = ("entra_signins", "m365_audit", "windows_security")

WINDOW_START = utc(2026, 12, 9, 0, 0)
WINDOW_END = utc(2026, 12, 15, 16, 0)

# Facts the ticket refers to. Keep these in sync with data/tickets/T-004.json.
USER = "alyssa.moreno"
HOST = "BWP-LT-07"
INSTALLER = r"C:\Users\alyssa.moreno\Downloads\PDFPro_Setup_2026.exe"
STEALER = r"C:\Users\alyssa.moreno\AppData\Roaming\NvContainer\nvhelper.exe"
EXFIL_IP = "203.0.113.120"
REPLAY_IP = "203.0.113.150"
EDGE_SIGNIN = utc(2026, 12, 10, 15, 38, 12)     # the session the stealer will take
STEALER_RUN = utc(2026, 12, 10, 15, 41, 20)     # 8:41 a.m. Mountain
CLEAN_SCAN = utc(2026, 12, 11, 17, 5, 33)
REPLAY = utc(2026, 12, 15, 9, 12, 44)           # 2:12 a.m. Mountain
FILES_DOWNLOADED = 38

ATTACKER_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"

IP_INTEL = {
    "198.51.100.200": ip_info("Denver", "Colorado", "US", 64510, "Mile High Business Fiber", ["business"],
                              "Brightwater Property Management office connection."),
    "198.51.100.210": ip_info("Denver", "Colorado", "US", 64511, "Rockies Wireless", ["mobile"]),
    "198.51.100.211": ip_info("Denver", "Colorado", "US", 64511, "Rockies Wireless", ["mobile"]),
    EXFIL_IP: ip_info("Ashburn", "Virginia", "US", 64500, "Northvale Cloud Hosting", ["hosting"],
                      "Virtual server hosting provider."),
    REPLAY_IP: ip_info("Aurora", "Colorado", "US", 64497, "Front Range Broadband", ["residential"],
                       "Residential broadband. No prior sign-ins from this tenant."),
}

STOLEN_FILES = [
    "Owner Statements/2026-11 Owner Statement - Elmwood Court.pdf",
    "Owner Statements/2026-11 Owner Statement - Larkspur Flats.pdf",
    "Owner Statements/Owner Payout Bank Details.xlsx",
    "Tenant Files/Elmwood Court - Lease Applications.zip",
    "Tenant Files/Larkspur Flats - Tenant Ledger 2026.xlsx",
    "Tenant Files/Security Deposit Register.xlsx",
]


def build_org() -> Org:
    d = "brightwaterpm.example.com"
    users = [
        User(f"grant.whitfield@{d}", "Grant Whitfield", "BWP-LT-01", "Owner"),
        User(f"nina.castellanos@{d}", "Nina Castellanos", "BWP-LT-02", "Property manager"),
        User(f"derrick.yoon@{d}", "Derrick Yoon", "BWP-LT-03", "Property manager"),
        User(f"hannah.reese@{d}", "Hannah Reese", "BWP-WS-04", "Leasing agent"),
        User(f"omar.haddad@{d}", "Omar Haddad", "BWP-WS-05", "Leasing agent"),
        User(f"julia.kerr@{d}", "Julia Kerr", "BWP-WS-06", "Maintenance coordinator"),
        User(f"{USER}@{d}", "Alyssa Moreno", HOST, "Accounting coordinator"),
        User(f"ray.dominguez@{d}", "Ray Dominguez", "BWP-WS-08", "Maintenance technician"),
        User(f"tess.pham@{d}", "Tess Pham", "BWP-WS-09", "Bookkeeper"),
        User(f"colin.archer@{d}", "Colin Archer", "BWP-WS-10", "Office administrator"),
        User(f"maya.lindholm@{d}", "Maya Lindholm", "BWP-WS-11", "Leasing agent"),
        User(f"victor.osei@{d}", "Victor Osei", "BWP-WS-12", "Property manager"),
    ]
    return Org(
        name="Brightwater Property Management",
        domain=d,
        tenant_id="e8d4b2a6-3f71-4c95-8a0e-6b1d7f2c9a43",
        utc_offset_hours=-7,
        office_ip="198.51.100.200",
        mobile_ips=["198.51.100.210", "198.51.100.211"],
        users=users,
        ip_intel=IP_INTEL,
    )


def generate(rng: random.Random) -> dict[str, list[dict]]:
    org = build_org()
    logs: dict[str, list[dict]] = {s: [] for s in SOURCES}
    alyssa = org.user(USER)

    for day in workdays(WINDOW_START, WINDOW_END):
        for source, events in noise_day(rng, org, day, WINDOW_START, WINDOW_END).items():
            logs[source].extend(events)

    # Every interactive sign-in gets a session ID; Alyssa's Edge session on 10 Dec is the one that gets stolen.
    for e in logs["entra_signins"]:
        e["sessionId"] = new_id(rng)
    stolen_session = new_id(rng)
    logs["entra_signins"].append({**entra_signin(rng, org, EDGE_SIGNIN, alyssa, org.office_ip, "OfficeHome", "Browser",
                                                 WINDOWS_UA, mfa_method="Mobile app notification",
                                                 additional_details="MFA completed in Azure AD"),
                                  "sessionId": stolen_session})

    # --- 10 Dec: the stealer -------------------------------------------------
    sec = logs["windows_security"]
    user = {"SubjectUserName": USER, "SubjectDomainName": "AzureAD"}
    sec.append(windows_event(STEALER_RUN - timedelta(seconds=15), 4688, HOST, {
        **user, "NewProcessName": INSTALLER,
        "ParentProcessName": r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "CommandLine": f'"{INSTALLER}"'}))
    sec.append(windows_event(STEALER_RUN, 4688, HOST, {
        **user, "NewProcessName": STEALER, "ParentProcessName": INSTALLER, "CommandLine": f'"{STEALER}" --silent'}))
    sec.append(windows_event(STEALER_RUN + timedelta(seconds=11), 4688, HOST, {
        **user, "NewProcessName": r"C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe",
        "ParentProcessName": STEALER,
        "CommandLine": ("powershell.exe -NoP -W Hidden -c \"Compress-Archive -Path "
                        "$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\\Network\\Cookies,"
                        "'$env:LOCALAPPDATA\\Microsoft\\Edge\\User Data\\Default\\Login Data' "
                        "-DestinationPath $env:TEMP\\e5.zip -Force\"")}))
    sec.append(windows_event(STEALER_RUN + timedelta(seconds=28), 5156, HOST, {
        "Application": r"\device\harddiskvolume3\users\alyssa.moreno\appdata\roaming\nvcontainer\nvhelper.exe",
        "Direction": "Outbound", "DestAddress": EXFIL_IP, "DestPort": 443, "Protocol": 6}))

    # 11 Dec: the partner's full scan, which finds nothing (the stealer was already quarantined).
    sec.append(windows_event(CLEAN_SCAN, 4688, HOST, {
        "SubjectUserName": f"{HOST}$", "SubjectDomainName": "WORKGROUP",
        "NewProcessName": r"C:\Program Files\Windows Defender\MpCmdRun.exe",
        "ParentProcessName": r"C:\Windows\System32\cmd.exe", "CommandLine": '"MpCmdRun.exe" -Scan -ScanType 2'}))

    # --- 15 Dec: the stolen session, replayed ---------------------------------
    logs["entra_signins"].append({**entra_signin(
        rng, org, REPLAY, alyssa, REPLAY_IP, "Office 365 SharePoint Online", "Browser", ATTACKER_UA,
        additional_details="MFA requirement satisfied by claim in the token", mfa_method="Previously satisfied"),
        "sessionId": stolen_session})
    when = REPLAY + timedelta(minutes=1)
    for i in range(FILES_DOWNLOADED):
        name = STOLEN_FILES[i] if i < len(STOLEN_FILES) else (
            f"{rng.choice(['Owner Statements', 'Tenant Files'])}/"
            f"{rng.choice(['Elmwood Court', 'Larkspur Flats', 'Quarry Row', 'Juniper Commons'])} - "
            f"{rng.choice(['Lease', 'Rent Roll', 'Owner Statement', 'Deposit Receipt', 'Application'])} {i:02d}.pdf")
        logs["m365_audit"].append(audit_event(
            rng, org, when, "FileDownloaded", alyssa, REPLAY_IP, "SharePoint", 6,
            ObjectId=f"https://brightwaterpm.sharepoint.example.com/{name}", UserAgent=ATTACKER_UA))
        when += timedelta(seconds=rng.randint(20, 55))
    logs["entra_signins"].append({**entra_signin(
        rng, org, when + timedelta(seconds=30), alyssa, REPLAY_IP, "One Outlook Web", "Browser", ATTACKER_UA,
        additional_details="MFA requirement satisfied by claim in the token", mfa_method="Previously satisfied"),
        "sessionId": stolen_session})
    for query in ("wire", "bank details", "ACH"):
        when += timedelta(minutes=1, seconds=rng.randint(0, 40))
        logs["m365_audit"].append(audit_event(rng, org, when, "SearchQueryInitiatedExchange", alyssa, REPLAY_IP,
                                              "Exchange", 50, QueryText=query, ClientInfoString="Client=OWA"))
    logs["m365_audit"].append(audit_event(rng, org, when + timedelta(minutes=2), "MailItemsAccessed", alyssa,
                                          REPLAY_IP, "Exchange", 50, MailAccessType="Bind",
                                          ClientInfoString="Client=OWA;Action=ViaProxy", OperationCount=17))

    for source in SOURCES:
        logs[source] = [e for e in logs[source] if WINDOW_START <= _event_time(e) < WINDOW_END]
    return logs
