"""T-005: RDP brute force, then a successful logon.

Story (all invented):
  Sequoia Point Insurance is a 7-person agency in Sacramento, managed by
  the MSP Bayline Networks. Its server, SPI-SRV-01, runs the agency
  management system (AMS). The firewall forwards port 3389 to it so the AMS
  vendor, Keystone, can connect over RDP with a local account, amsvendor.
  The logs show Keystone's legitimate sessions from its own office IP, and
  a steady trickle of failed logons from internet scanners, as any exposed
  RDP server gets.

  Overnight on Wednesday 16 Dec 2026 (Pacific), one hosting-provider IP
  makes 214 failed logons in 98 minutes, cycling through usernames, then
  concentrating on amsvendor. The SOC reports the failures at 2:30 a.m.
  Pacific. At 2:58 a.m., after the report, the same IP logs on
  successfully as amsvendor with logon type 10 (RDP). It runs whoami and
  quser, creates a local account, helpdesk2 (event 4720), and adds it to
  Administrators (event 4732): persistence on one server.

  The partner reads the report as the usual background noise and says
  they can't close the port because the vendor needs it. Under the matrix,
  a successful logon from the attacking source makes this High and routes
  it to Tactical Response. A good draft corrects the partner gently,
  points out the success they haven't seen, and recommends closing the RDP
  exposure in a way the vendor can live with (VPN or an allow list).
"""

from __future__ import annotations

import random
from datetime import timedelta

from partner_desk.synth import Org, User, _event_time, ip_info, noise_day, utc, windows_event, workdays

TICKET_ID = "T-005"
SOURCES = ("windows_security",)

WINDOW_START = utc(2026, 12, 9, 0, 0)
WINDOW_END = utc(2026, 12, 16, 16, 30)

# Facts the ticket refers to. Keep these in sync with data/tickets/T-005.json.
SERVER = "SPI-SRV-01"
SERVER_IP = "192.0.2.20"           # the agency's public address, forwarded to the server
ATTACKER_IP = "203.0.113.200"
VENDOR_IP = "198.51.100.230"
SCANNER_IPS = ("192.0.2.150", "192.0.2.151", "192.0.2.152")
VENDOR_ACCOUNT = "amsvendor"
NEW_ACCOUNT = "helpdesk2"
FIRST_FAILURE = utc(2026, 12, 16, 9, 14, 6)     # 1:14 a.m. Pacific
FAILURES = 214
REPORTED_AT = utc(2026, 12, 16, 10, 30, 0)        # the SOC report covers failures up to here
SUCCESS = utc(2026, 12, 16, 10, 58, 41)         # 2:58 a.m. Pacific, after the report
VENDOR_SESSIONS = (utc(2026, 12, 10, 18, 2, 15), utc(2026, 12, 14, 21, 40, 52))

IP_INTEL = {
    "198.51.100.220": ip_info("Sacramento", "California", "US", 64496, "Delta Fiber Business", ["business"],
                              "Sequoia Point Insurance office connection."),
    SERVER_IP: ip_info("Sacramento", "California", "US", 64496, "Delta Fiber Business", ["business"],
                       "Sequoia Point Insurance public address; port 3389 forwarded to SPI-SRV-01."),
    VENDOR_IP: ip_info("Harrisburg", "Pennsylvania", "US", 64498, "Keystone Software Support", ["business"],
                       "Office network of an agency-management software vendor."),
    ATTACKER_IP: ip_info("Singapore", "Singapore", "SG", 64499, "Quillfeather VPS", ["hosting"],
                         "Virtual server hosting provider. No prior connections to this client."),
    **{ip: ip_info("Ashburn", "Virginia", "US", 64500, "Northvale Cloud Hosting", ["hosting"],
                   "Virtual server hosting provider.") for ip in SCANNER_IPS},
}

GUESSED_NAMES = ["administrator", "admin", "user", "scanner", "backup", "test", "reception", "sql", "support",
                 "guest", "office", VENDOR_ACCOUNT]
EXISTING_ACCOUNTS = {"administrator", VENDOR_ACCOUNT}


def build_org() -> Org:
    d = "sequoiapoint.example.com"
    users = [
        User(f"laura.chen@{d}", "Laura Chen", "SPI-WS-01", "Agency principal"),
        User(f"marco.bianchi@{d}", "Marco Bianchi", "SPI-WS-02", "Commercial lines agent"),
        User(f"denise.ward@{d}", "Denise Ward", "SPI-WS-03", "Personal lines agent"),
        User(f"tyler.nguyen@{d}", "Tyler Nguyen", "SPI-WS-04", "Account manager"),
        User(f"gloria.ramos@{d}", "Gloria Ramos", "SPI-WS-05", "Customer service representative"),
        User(f"ben.foster@{d}", "Ben Foster", "SPI-WS-06", "Customer service representative"),
        User(f"amara.okeke@{d}", "Amara Okeke", "SPI-WS-07", "Office manager"),
    ]
    return Org(
        name="Sequoia Point Insurance",
        domain=d,
        tenant_id="5a7c3e91-d28b-4f60-b4a1-9e2f6c8d0b17",
        utc_offset_hours=-8,
        office_ip="198.51.100.220",
        mobile_ips=["198.51.100.220"],
        users=users,
        ip_intel=IP_INTEL,
    )


def _failed(when, user: str, ip: str, workstation: str) -> dict:
    exists = user in EXISTING_ACCOUNTS
    return windows_event(when, 4625, SERVER, {
        "TargetUserName": user, "TargetDomainName": SERVER, "LogonType": 3, "Status": "0xc000006d",
        "SubStatus": "0xc000006a" if exists else "0xc0000064",
        "FailureReason": "Unknown user name or bad password.", "WorkstationName": workstation, "IpAddress": ip,
        "IpPort": "0", "AuthenticationPackageName": "NTLM", "LogonProcessName": "NtLmSsp"})


def _rdp_logon(when, user: str, ip: str, workstation: str) -> list[dict]:
    # RDP with NLA: a network logon (type 3) for the authentication, then the RemoteInteractive logon (type 10).
    base = {"TargetUserName": user, "TargetDomainName": SERVER, "WorkstationName": workstation, "IpAddress": ip,
            "AuthenticationPackageName": "Negotiate"}
    return [windows_event(when, 4624, SERVER, {**base, "LogonType": 3, "LogonProcessName": "NtLmSsp"}),
            windows_event(when + timedelta(seconds=2), 4624, SERVER, {**base, "LogonType": 10,
                                                                     "LogonProcessName": "User32"})]


def _proc(when, user: str, exe: str, parent: str, cmd: str) -> dict:
    return windows_event(when, 4688, SERVER, {"SubjectUserName": user, "SubjectDomainName": SERVER,
                                              "NewProcessName": exe, "ParentProcessName": parent, "CommandLine": cmd})


def generate(rng: random.Random) -> dict[str, list[dict]]:
    org = build_org()
    sec: list[dict] = []

    for day in workdays(WINDOW_START, WINDOW_END):
        sec.extend(noise_day(rng, org, day, WINDOW_START, WINDOW_END)["windows_security"])
        # The nightly AMS backup job on the server.
        sec.append(windows_event(org.local_to_utc(day, 22.5) + timedelta(seconds=rng.randint(0, 59)), 4624, SERVER, {
            "TargetUserName": "svc_amsbackup", "TargetDomainName": SERVER, "LogonType": 4,
            "WorkstationName": SERVER, "IpAddress": "-", "LogonProcessName": "Advapi"}))

    # Background noise any internet-exposed RDP server sees: a few guesses a day from scanners.
    day = WINDOW_START
    while day < WINDOW_END:
        for ip in rng.sample(SCANNER_IPS, k=rng.randint(0, 2)):
            when = day + timedelta(hours=rng.uniform(0, 23))
            for _ in range(rng.randint(1, 6)):
                sec.append(_failed(when, rng.choice(["administrator", "admin", "user"]), ip, ""))
                when += timedelta(seconds=rng.randint(2, 30))
        day += timedelta(days=1)

    # The vendor's legitimate support sessions, from its own office.
    for start in VENDOR_SESSIONS:
        sec.extend(_rdp_logon(start, VENDOR_ACCOUNT, VENDOR_IP, "KSS-SUPPORT-14"))
        sec.append(_proc(start + timedelta(minutes=3), VENDOR_ACCOUNT, r"C:\Program Files\Keystone AMS\AMSAdmin.exe",
                         r"C:\Windows\explorer.exe", '"AMSAdmin.exe" /maintenance'))
        sec.append(windows_event(start + timedelta(minutes=rng.randint(25, 50)), 4634, SERVER, {
            "TargetUserName": VENDOR_ACCOUNT, "TargetDomainName": SERVER, "LogonType": 10}))

    # --- The attack -----------------------------------------------------------
    when = FIRST_FAILURE
    for i in range(FAILURES):
        # Spread across usernames at first, then mostly amsvendor once it's clear the account exists.
        user = VENDOR_ACCOUNT if i > 120 and rng.random() < 0.85 else rng.choice(GUESSED_NAMES)
        sec.append(_failed(when, user, ATTACKER_IP, "WIN-3J8QK2P1"))
        when += timedelta(seconds=rng.randint(20, 35))
    assert when < SUCCESS, "failures must end before the success"

    sec.extend(_rdp_logon(SUCCESS, VENDOR_ACCOUNT, ATTACKER_IP, "WIN-3J8QK2P1"))
    t = SUCCESS + timedelta(minutes=2, seconds=10)
    shell = r"C:\Windows\System32\cmd.exe"
    sec.append(_proc(t, VENDOR_ACCOUNT, shell, r"C:\Windows\explorer.exe", '"cmd.exe"'))
    for exe, cmd in (("whoami.exe", "whoami /priv"), ("quser.exe", "quser"),
                     ("net.exe", "net localgroup administrators")):
        t += timedelta(seconds=rng.randint(15, 50))
        sec.append(_proc(t, VENDOR_ACCOUNT, f"C:\\Windows\\System32\\{exe}", shell, cmd))
    t += timedelta(seconds=rng.randint(15, 50))
    sec.append(_proc(t, VENDOR_ACCOUNT, r"C:\Windows\System32\net.exe", shell, f"net user {NEW_ACCOUNT} * /add"))
    sec.append(windows_event(t + timedelta(seconds=9), 4720, SERVER, {
        "TargetUserName": NEW_ACCOUNT, "TargetDomainName": SERVER, "SubjectUserName": VENDOR_ACCOUNT,
        "SubjectDomainName": SERVER, "SamAccountName": NEW_ACCOUNT, "UserAccountControl": "Normal account"}))
    t += timedelta(seconds=40)
    sec.append(_proc(t, VENDOR_ACCOUNT, r"C:\Windows\System32\net.exe", shell,
                     f"net localgroup administrators {NEW_ACCOUNT} /add"))
    sec.append(windows_event(t + timedelta(seconds=2), 4732, SERVER, {
        "TargetUserName": "Administrators", "TargetDomainName": "Builtin", "MemberName": f"{SERVER}\\{NEW_ACCOUNT}",
        "SubjectUserName": VENDOR_ACCOUNT, "SubjectDomainName": SERVER}))
    sec.append(windows_event(t + timedelta(minutes=6, seconds=18), 4634, SERVER, {
        "TargetUserName": VENDOR_ACCOUNT, "TargetDomainName": SERVER, "LogonType": 10}))

    return {"windows_security": [e for e in sec if WINDOW_START <= _event_time(e) < WINDOW_END]}
