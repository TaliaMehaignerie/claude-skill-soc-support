"""Shared building blocks for synthetic logs.

Event shapes are modeled on real field names (Entra sign-in logs, the
Microsoft 365 unified audit log, Windows Security events) but trimmed to the
fields the scenarios need. Every value is invented:

- IPs come only from the RFC 5737 documentation ranges.
- ASNs come only from the RFC 5398 documentation ranges (AS64496-AS64511 and AS65536-AS65551).
- Domains are subdomains of example.com.
"""

from __future__ import annotations

import ipaddress
import random
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone

UTC = timezone.utc

DOC_NETWORKS = [ipaddress.ip_network(n) for n in ("192.0.2.0/24", "198.51.100.0/24", "203.0.113.0/24")]
IP_TAGS = {"vpn", "hosting", "residential", "mobile", "business", "tor"}


def is_doc_ip(ip: str) -> bool:
    return any(ipaddress.ip_address(ip) in net for net in DOC_NETWORKS)


def ts(dt: datetime) -> str:
    return dt.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%SZ")


def utc(year: int, month: int, day: int, hour: int = 0, minute: int = 0, second: int = 0) -> datetime:
    return datetime(year, month, day, hour, minute, second, tzinfo=UTC)


def new_id(rng: random.Random) -> str:
    return str(uuid.UUID(int=rng.getrandbits(128), version=4))


# --------------------------------------------------------------------------
# IP intelligence
# --------------------------------------------------------------------------

def ip_info(city: str, region: str, country: str, asn: int, org: str, tags: list[str], note: str = "") -> dict:
    assert 64496 <= asn <= 64511 or 65536 <= asn <= 65551, f"ASN {asn} is outside the documentation ranges"
    assert set(tags) <= IP_TAGS, f"unknown tags {set(tags) - IP_TAGS}"
    info = {"city": city, "region": region, "country": country, "asn": f"AS{asn}", "org": org, "tags": tags}
    if note:
        info["note"] = note
    return info


# --------------------------------------------------------------------------
# Organizations
# --------------------------------------------------------------------------

@dataclass
class User:
    upn: str
    display_name: str
    host: str
    role: str = ""


@dataclass
class Org:
    name: str
    domain: str
    tenant_id: str
    utc_offset_hours: int          # e.g. -6 for US Central in winter
    office_ip: str
    mobile_ips: list[str]
    users: list[User]
    ip_intel: dict[str, dict] = field(default_factory=dict)

    def user(self, local_part: str) -> User:
        return next(u for u in self.users if u.upn.split("@")[0] == local_part)

    def local_to_utc(self, day: datetime, hour: float) -> datetime:
        return day + timedelta(hours=hour - self.utc_offset_hours)


# --------------------------------------------------------------------------
# Event builders
# --------------------------------------------------------------------------

WINDOWS_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0"
OUTLOOK_UA = "Microsoft Office/16.0 (Windows NT 10.0; Microsoft Outlook 16.0.18129; Pro)"
TEAMS_UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Teams/24295.605.3225.8804"
IOS_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Mobile/15E148 Outlook-iOS/2.0"

NORMAL_APPS = [
    ("Microsoft Outlook", "Mobile Apps and Desktop clients", OUTLOOK_UA),
    ("Microsoft Teams", "Mobile Apps and Desktop clients", TEAMS_UA),
    ("Office 365 SharePoint Online", "Browser", WINDOWS_UA),
    ("OfficeHome", "Browser", WINDOWS_UA),
]


def entra_signin(
    rng: random.Random,
    org: Org,
    when: datetime,
    user: User,
    ip: str,
    app: str,
    client_app: str,
    user_agent: str,
    *,
    error_code: int = 0,
    failure_reason: str = "",
    additional_details: str = "",
    conditional_access: str = "success",
    auth_requirement: str = "multiFactorAuthentication",
    mfa_method: str | None = None,
) -> dict:
    intel = org.ip_intel[ip]
    event = {
        "createdDateTime": ts(when),
        "id": new_id(rng),
        "correlationId": new_id(rng),
        "userPrincipalName": user.upn,
        "userDisplayName": user.display_name,
        "appDisplayName": app,
        "clientAppUsed": client_app,
        "ipAddress": ip,
        "location": {"city": intel["city"], "state": intel["region"], "countryOrRegion": intel["country"]},
        "status": {"errorCode": error_code, "failureReason": failure_reason or ("Other." if error_code == 0 else ""),
                   "additionalDetails": additional_details},
        "conditionalAccessStatus": conditional_access,
        "authenticationRequirement": auth_requirement,
        "isInteractive": True,
        "userAgent": user_agent,
    }
    if mfa_method:
        event["mfaDetail"] = {"authMethod": mfa_method}
    return event


def audit_event(
    rng: random.Random,
    org: Org,
    when: datetime,
    operation: str,
    user: User,
    ip: str,
    workload: str,
    record_type: int,
    result: str = "Succeeded",
    **extra,
) -> dict:
    return {
        "CreationTime": ts(when),
        "Id": new_id(rng),
        "Operation": operation,
        "OrganizationId": org.tenant_id,
        "RecordType": record_type,
        "ResultStatus": result,
        "UserId": user.upn,
        "Workload": workload,
        "ClientIP": ip,
        **extra,
    }


def windows_event(when: datetime, event_id: int, computer: str, data: dict, channel: str = "Security") -> dict:
    return {"TimeCreated": ts(when), "EventID": event_id, "Channel": channel, "Computer": computer, "EventData": data}


# --------------------------------------------------------------------------
# Noise: an ordinary working day for every user in an org
# --------------------------------------------------------------------------

NORMAL_PROCESSES = [
    (r"C:\Program Files\Microsoft Office\root\Office16\OUTLOOK.EXE", r"C:\Windows\explorer.exe", '"OUTLOOK.EXE"'),
    (r"C:\Program Files\Microsoft Office\root\Office16\EXCEL.EXE", r"C:\Windows\explorer.exe", '"EXCEL.EXE" /dde'),
    (r"C:\Program Files\Microsoft Office\root\Office16\WINWORD.EXE", r"C:\Windows\explorer.exe", '"WINWORD.EXE" /n'),
    (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Windows\explorer.exe", '"msedge.exe"'),
    (r"C:\Users\{user}\AppData\Local\Microsoft\Teams\current\Teams.exe", r"C:\Windows\explorer.exe", '"Teams.exe"'),
    (r"C:\Program Files\Adobe\Acrobat DC\Acrobat\Acrobat.exe", r"C:\Windows\explorer.exe", '"Acrobat.exe"'),
    (r"C:\Windows\System32\notepad.exe", r"C:\Windows\explorer.exe", '"notepad.exe"'),
    (r"C:\Windows\System32\svchost.exe", r"C:\Windows\System32\services.exe", r"C:\Windows\system32\svchost.exe -k netsvcs -p"),
]

NORMAL_FILES = ["Client Engagement Letter.docx", "Q4 Reconciliation.xlsx", "Payroll Schedule 2026.xlsx",
                "Tax Organizer - Template.pdf", "Office Procedures.docx", "Vendor List.xlsx"]


def workdays(start: datetime, end: datetime) -> list[datetime]:
    days, day = [], start.replace(hour=0, minute=0, second=0)
    while day < end:
        if day.weekday() < 5:
            days.append(day)
        day += timedelta(days=1)
    return days


def noise_day(rng: random.Random, org: Org, day: datetime, start: datetime, end: datetime,
              skip: set[str] = frozenset()) -> dict[str, list[dict]]:
    """One ordinary workday for every user not in `skip`, clipped to [start, end)."""
    out: dict[str, list[dict]] = {"entra_signins": [], "m365_audit": [], "windows_security": []}

    def at(hour: float) -> datetime:
        return org.local_to_utc(day, hour) + timedelta(seconds=rng.randint(0, 59))

    for u in org.users:
        if u.upn in skip:
            continue
        local = u.upn.split("@")[0]
        arrive = rng.uniform(7.6, 8.9)
        leave = rng.uniform(16.4, 17.6)

        # Windows: logon, a few unlocks, ordinary programs, the odd mistyped password.
        if rng.random() < 0.12:
            out["windows_security"].append(windows_event(at(arrive - 0.01), 4625, u.host, {
                "TargetUserName": local, "TargetDomainName": "AzureAD", "LogonType": 2, "Status": "0xc000006d",
                "SubStatus": "0xc000006a", "FailureReason": "Unknown user name or bad password.",
                "WorkstationName": u.host, "IpAddress": "127.0.0.1"}))
        out["windows_security"].append(windows_event(at(arrive), 4624, u.host, {
            "TargetUserName": local, "TargetDomainName": "AzureAD", "LogonType": 2,
            "WorkstationName": u.host, "IpAddress": "127.0.0.1", "LogonProcessName": "User32"}))
        for _ in range(rng.randint(1, 3)):
            out["windows_security"].append(windows_event(at(rng.uniform(arrive + 1, leave)), 4624, u.host, {
                "TargetUserName": local, "TargetDomainName": "AzureAD", "LogonType": 7,
                "WorkstationName": u.host, "IpAddress": "127.0.0.1", "LogonProcessName": "User32"}))
        for _ in range(rng.randint(5, 10)):
            exe, parent, cmd = rng.choice(NORMAL_PROCESSES)
            exe = exe.format(user=local)
            out["windows_security"].append(windows_event(at(rng.uniform(arrive, leave)), 4688, u.host, {
                "SubjectUserName": local, "SubjectDomainName": "AzureAD", "NewProcessName": exe,
                "ParentProcessName": parent, "CommandLine": cmd}))

        # Entra: desktop apps at the office, sometimes a phone in the evening.
        for app, client_app, ua in rng.sample(NORMAL_APPS, k=rng.randint(2, 4)):
            out["entra_signins"].append(entra_signin(rng, org, at(rng.uniform(arrive, arrive + 1.5)), u,
                                                     org.office_ip, app, client_app, ua, mfa_method="Previously satisfied"))
        if rng.random() < 0.35:
            out["entra_signins"].append(entra_signin(rng, org, at(rng.uniform(18, 21.5)), u, rng.choice(org.mobile_ips),
                                                     "Microsoft Outlook", "Mobile Apps and Desktop clients", IOS_UA,
                                                     mfa_method="Previously satisfied"))

        # M365 audit: mail sync, sends, file access.
        out["m365_audit"].append(audit_event(rng, org, at(arrive + 0.02), "UserLoggedIn", u, org.office_ip,
                                             "AzureActiveDirectory", 15, result="Success"))
        for _ in range(rng.randint(3, 7)):
            out["m365_audit"].append(audit_event(rng, org, at(rng.uniform(arrive, leave)), "MailItemsAccessed", u,
                                                 org.office_ip, "Exchange", 50, MailAccessType="Sync",
                                                 ClientInfoString="Client=MSExchangeRPC; Outlook",
                                                 OperationCount=rng.randint(1, 40)))
        for _ in range(rng.randint(1, 4)):
            out["m365_audit"].append(audit_event(rng, org, at(rng.uniform(arrive, leave)), "Send", u, org.office_ip,
                                                 "Exchange", 2, ClientInfoString="Client=MSExchangeRPC; Outlook"))
        for _ in range(rng.randint(1, 4)):
            op = rng.choice(["FileAccessed", "FileAccessed", "FileModified"])
            out["m365_audit"].append(audit_event(rng, org, at(rng.uniform(arrive, leave)), op, u, org.office_ip,
                                                 "SharePoint", 6, ObjectId=f"https://{org.domain.split('.')[0]}.sharepoint.example.com/Shared Documents/{rng.choice(NORMAL_FILES)}"))

    for source in out:
        out[source] = [e for e in out[source] if start <= _event_time(e) < end]
    return out


def _event_time(event: dict) -> datetime:
    raw = event.get("createdDateTime") or event.get("CreationTime") or event.get("TimeCreated") or event.get("timestamp")
    return datetime.strptime(raw, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=UTC)


def event_time(event: dict) -> str:
    return event.get("createdDateTime") or event.get("CreationTime") or event.get("TimeCreated") or event.get("timestamp")
