"""T-007: firewall logs stopped reaching the SIEM after a configuration change.

Story (all invented):
  Fernhill Legal is a 10-person law firm in Portland, Oregon, managed by
  the MSP Larchmont Systems. Its firewall, FHL-FW-01, sends syslog to the
  SIEM collector on port 514. On Monday 14 Dec 2026 at 3:41 p.m. Pacific, a
  Larchmont technician (admin account tlarsen, from Larchmont's office IP)
  logs in to the firewall and edits the syslog settings, changing the port
  from 514 to 5140. The firewall logs the change and reloads its logging,
  and that is the last event the SIEM receives from it.

  Three days later the partner notices the gap. As far as they know,
  nobody has touched the firewall, and they ask whether the SOC's collector
  is down and whether they're "blind". The Windows and Microsoft 365 sign-in
  logs kept arriving the whole time and show nothing unusual.

  This is not a SOC issue: under the matrix it is Low and belongs to
  Product Support. A good draft gathers the timeline (last event received,
  the config change, who made it and from where), hands off to Product
  Support with it, answers "are we blind?" with what is still flowing, and
  points the partner at the change without blaming anyone. The change was
  made by the partner's own admin account from the partner's office, which
  argues against an attacker switching logging off, but the draft shouldn't
  claim more than the logs show.
"""

from __future__ import annotations

import random
from datetime import timedelta

from partner_desk.synth import Org, User, _event_time, ip_info, noise_day, ts, utc, workdays

TICKET_ID = "T-007"
SOURCES = ("firewall_syslog", "windows_security", "entra_signins")

WINDOW_START = utc(2026, 12, 11, 0, 0)
WINDOW_END = utc(2026, 12, 17, 17, 0)

# Facts the ticket refers to. Keep these in sync with data/tickets/T-007.json.
FIREWALL = "FHL-FW-01"
COLLECTOR_IP = "192.0.2.10"
ADMIN = "tlarsen"
MSP_IP = "198.51.100.60"
ADMIN_LOGIN = utc(2026, 12, 14, 23, 38, 14)      # 3:38 p.m. Pacific
CONFIG_CHANGE = utc(2026, 12, 14, 23, 41, 58)    # 3:41 p.m. Pacific
LAST_EVENT = utc(2026, 12, 14, 23, 42, 3)        # logging reloaded; nothing after this

LAN = [f"192.0.2.{n}" for n in range(101, 111)]  # internal addresses (documentation range, standing in for a LAN)
DESTINATIONS = {
    "203.0.113.30": "files.cloudstore.example.com",
    "203.0.113.31": "outlook.mailhost.example.com",
    "203.0.113.32": "docs.casebridge.example.com",
}

IP_INTEL = {
    "198.51.100.120": ip_info("Portland", "Oregon", "US", 65539, "Willamette Business Internet", ["business"],
                              "Fernhill Legal office connection."),
    "198.51.100.121": ip_info("Portland", "Oregon", "US", 65540, "Cascade Mobile", ["mobile"]),
    MSP_IP: ip_info("Portland", "Oregon", "US", 65541, "Larchmont Systems", ["business"],
                    "Office network of the MSP Larchmont Systems."),
    COLLECTOR_IP: ip_info("Seattle", "Washington", "US", 65542, "Managed SIEM collector", ["hosting"],
                          "Syslog collector for this client's managed SIEM; listens on UDP 514."),
    **{ip: ip_info("Portland", "Oregon", "US", 65539, "Fernhill Legal LAN", ["business"],
                   "Internal address on Fernhill Legal's office network.") for ip in LAN},
    **{ip: ip_info("San Jose", "California", "US", 65543, "Cloudstore Networks", ["hosting"],
                   f"Serves {host}.") for ip, host in DESTINATIONS.items()},
}


def build_org() -> Org:
    d = "fernhilllegal.example.com"
    users = [
        User(f"margaret.osei@{d}", "Margaret Osei", "FHL-WS-01", "Managing partner"),
        User(f"daniel.kraus@{d}", "Daniel Kraus", "FHL-WS-02", "Partner"),
        User(f"fiona.brennan@{d}", "Fiona Brennan", "FHL-WS-03", "Associate"),
        User(f"theo.vasquez@{d}", "Theo Vasquez", "FHL-WS-04", "Associate"),
        User(f"lucy.harrow@{d}", "Lucy Harrow", "FHL-WS-05", "Paralegal"),
        User(f"amir.sadeghi@{d}", "Amir Sadeghi", "FHL-WS-06", "Paralegal"),
        User(f"helen.park@{d}", "Helen Park", "FHL-WS-07", "Legal assistant"),
        User(f"jonah.reid@{d}", "Jonah Reid", "FHL-WS-08", "Legal assistant"),
        User(f"carla.mendes@{d}", "Carla Mendes", "FHL-WS-09", "Office manager"),
        User(f"peter.lowe@{d}", "Peter Lowe", "FHL-WS-10", "Billing specialist"),
    ]
    return Org(
        name="Fernhill Legal",
        domain=d,
        tenant_id="7e1b5d29-c3a8-4f04-91d6-3a5e8b2f6c90",
        utc_offset_hours=-8,
        office_ip="198.51.100.120",
        mobile_ips=["198.51.100.121"],
        users=users,
        ip_intel=IP_INTEL,
    )


def _syslog(when, level: str, message: str, **fields) -> dict:
    return {"timestamp": ts(when), "host": FIREWALL, "facility": "local7", "severity": level,
            **fields, "message": message}


def _traffic(rng: random.Random, org: Org, start, end) -> list[dict]:
    """Ordinary outbound traffic from the office, busier in working hours."""
    out, when = [], start
    while when < end:
        local_hour = (when.hour + org.utc_offset_hours) % 24
        busy = 7 <= local_hour < 18 and when.weekday() < 5
        when += timedelta(seconds=rng.randint(90, 240) if busy else rng.randint(900, 2400))
        if when >= end:
            break
        src, (dst, host) = rng.choice(LAN), rng.choice(list(DESTINATIONS.items()))
        action = "accept" if rng.random() < 0.97 else "deny"
        out.append(_syslog(when, "notice", f"type=traffic action={action} proto=6 dstport=443 hostname={host}",
                           src_ip=src, dst_ip=dst, action=action))
    return out


def generate(rng: random.Random) -> dict[str, list[dict]]:
    org = build_org()
    logs: dict[str, list[dict]] = {s: [] for s in SOURCES}

    for day in workdays(WINDOW_START, WINDOW_END):
        noise = noise_day(rng, org, day, WINDOW_START, WINDOW_END)
        for source in ("windows_security", "entra_signins"):
            logs[source].extend(noise[source])

    # Firewall syslog: traffic until the change, a daily config backup by the partner's tooling, then silence.
    fw = logs["firewall_syslog"]
    fw.extend(_traffic(rng, org, WINDOW_START, ADMIN_LOGIN))
    day = WINDOW_START
    while day < ADMIN_LOGIN:
        when = org.local_to_utc(day, 2) + timedelta(seconds=rng.randint(0, 59))
        if when < ADMIN_LOGIN:
            fw.append(_syslog(when, "information", 'type=event subtype=system logdesc="Configuration backup completed"',
                              user="backup-agent"))
        day += timedelta(days=1)

    fw.append(_syslog(ADMIN_LOGIN, "information", 'type=event subtype=system logdesc="Admin login successful" ui=https',
                      user=ADMIN, src_ip=MSP_IP))
    fw.append(_syslog(CONFIG_CHANGE, "warning",
                      'type=event subtype=system logdesc="Object attribute configured" cfgpath="log.syslogd.setting" '
                      f'cfgattr="port[514->5140]" server={COLLECTOR_IP} action=edit',
                      user=ADMIN, src_ip=MSP_IP))
    fw.append(_syslog(LAST_EVENT, "notice", 'type=event subtype=system logdesc="Syslog settings reloaded"'))

    for source in SOURCES:
        logs[source] = [e for e in logs[source] if WINDOW_START <= _event_time(e) < WINDOW_END]
    return logs
