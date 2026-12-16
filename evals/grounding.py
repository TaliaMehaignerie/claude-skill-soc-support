"""Grounding check: every checkable fact in a ticket's drafts must exist in that ticket's data.

    uv run python -m evals.grounding T-001            # checks outputs/T-001/*.md
    uv run python -m evals.grounding T-001 --drafts path/to/drafts

No AI is involved. The check extracts identifiers from the drafts and looks
each one up:

  ip         IPv4 addresses                  -> the ticket and its logs
  email      email addresses                 -> the ticket and its logs
  domain     example.com/.net/.org domains   -> ticket, logs, KB (all synthetic identifiers use
             these reserved domains; real sites such as learn.microsoft.com are citations, not facts)
  host       hostnames like HLA-WS-04        -> ticket and logs
  asn        AS numbers like AS64500         -> IP intelligence for this ticket's IPs
  event_id   "Event 4624", "event ID 7045"   -> event IDs in the logs, or named in the KB
  error_code "error 500121"                  -> error codes in the logs
  timestamp  ISO 8601 UTC times              -> times in the ticket and logs (exact if seconds given)
  time       clock times like 7:03 a.m.      -> the same times, in UTC or the client's timezone

IPs, emails and domains must match exactly, not as substrings.

Allowed derived times: ticket created_at plus each next_check interval in
the escalation matrix (the handoff's "next check" is computed, not invented).

It cannot check meaning: a draft can cite real values and still misread
them. That is what human review and the other eval checks are for.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

from partner_desk import DATA_DIR, OUTPUTS_DIR
from partner_desk.matrix import load_matrix

KB_DIR = DATA_DIR / "kb"

# Not preceded by "/" so "Chrome/131.0.0.0" isn't an IP.
IPV4 = re.compile(r"(?<![/\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w|\.\d)")  # a sentence-ending "." is fine
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
DOMAIN = re.compile(r"(?<![@\w.-])(?:[a-z0-9-]+\.)+[a-z]{2,}(?![\w-])", re.I)
HOST = re.compile(r"\b[A-Z][A-Z0-9]*(?:-[A-Z0-9]+)+\b")
ASN = re.compile(r"\bAS\d{4,6}\b")
EVENT_ID = re.compile(r"\bevent(?:\s*id)?s?\s*[:#]?\s*(\d{4})s?\b", re.I)
ERROR_CODE = re.compile(r"\berror(?:\s*code)?\s*[:#]?\s*(\d{5,6})\b", re.I)
ISO = re.compile(r"\b(\d{4}-\d{2}-\d{2})T(\d{2}):(\d{2})(?::(\d{2}))?(?:\.\d+)?(Z|[+-]\d{2}:\d{2})?")
CLOCK = re.compile(r"(?<![\d:T-])(\d{1,2}):(\d{2})(?::\d{2})?(?![\d:])")

TICKET_ID = re.compile(r"^T-\d{3}$")
RESERVED = re.compile(r"(?:^|\.)example\.(?:com|net|org)$", re.I)
NOT_HOSTS = {"UTC", "GMT", "UTF", "SHA", "ISO", "RFC", "AES", "TLS", "SSL", "CVE"}


@dataclass
class Finding:
    file: str
    line: int
    kind: str
    value: str


@dataclass
class GroundingResult:
    ticket_id: str
    drafts: list[str]
    facts_checked: int = 0
    by_kind: dict[str, int] = field(default_factory=dict)
    ungrounded: list[Finding] = field(default_factory=list)

    @property
    def passed(self) -> bool:
        return bool(self.drafts) and not self.ungrounded

    def to_dict(self) -> dict:
        return {**asdict(self), "passed": self.passed}


# --------------------------------------------------------------------------
# What the ticket's data contains
# --------------------------------------------------------------------------

def _parse_utc(raw: str) -> datetime:
    return datetime.fromisoformat(raw.replace("Z", "+00:00")).astimezone(timezone.utc)


def _duration(text: str) -> timedelta | None:
    m = re.match(r"(\d+)\s*(hour|minute)s?$", text.strip())
    if not m:
        return None
    n = int(m.group(1))
    return timedelta(hours=n) if m.group(2) == "hour" else timedelta(minutes=n)


class TicketData:
    def __init__(self, ticket_id: str, data_dir: Path = DATA_DIR):
        self.ticket = json.loads((data_dir / "tickets" / f"{ticket_id}.json").read_text(encoding="utf-8"))
        ticket_text = json.dumps(self.ticket)
        log_lines = []
        self.event_ids: set[int] = set()
        self.error_codes: set[int] = set()
        self.hosts: set[str] = set()
        times: set[datetime] = set()
        for path in sorted((data_dir / "logs" / ticket_id).glob("*.jsonl")):
            for line in path.read_text(encoding="utf-8").splitlines():
                log_lines.append(line)
                e = json.loads(line)
                if "EventID" in e:
                    self.event_ids.add(int(e["EventID"]))
                if "Computer" in e:
                    self.hosts.add(e["Computer"].upper())
                code = (e.get("status") or {}).get("errorCode")
                if code:
                    self.error_codes.add(int(code))
        self.text = ticket_text + "\n" + "\n".join(log_lines)
        self.text_lower = self.text.lower()
        self.hosts |= {h.upper() for h in HOST.findall(ticket_text)}
        self.ips = set(IPV4.findall(self.text))
        self.emails = {e.lower() for e in EMAIL.findall(self.text)}
        self.domains = {d.lower() for d in DOMAIN.findall(EMAIL.sub(" ", self.text))} | \
                       {e.split("@", 1)[1] for e in self.emails}

        for m in ISO.finditer(self.text):
            times.add(_parse_utc(m.group(0) if m.group(5) else m.group(0) + "Z"))
        created = _parse_utc(self.ticket["created_at"])
        for level in load_matrix().severity_levels:
            delta = _duration(level.next_check)
            if delta:
                times.add(created + delta)
        self.times = times
        self.minutes = {t.replace(second=0) for t in times}

        tz = ZoneInfo(self.ticket.get("client", {}).get("timezone", "UTC"))
        self.clock_times = {(t.hour % 12, t.minute) for t in times} | \
                           {(t.astimezone(tz).hour % 12, t.astimezone(tz).minute) for t in times}

        intel = json.loads((data_dir / "ip_intel.json").read_text(encoding="utf-8"))
        self.asns = {intel[ip]["asn"] for ip in self.ips if ip in intel}

        kb = "\n".join(p.read_text(encoding="utf-8") for p in sorted((data_dir / "kb").glob("*.md")))
        self.domains |= {d.lower() for d in DOMAIN.findall(EMAIL.sub(" ", kb))}
        self.kb_event_ids = {int(m.group(1)) for m in EVENT_ID.finditer(kb)}


# --------------------------------------------------------------------------
# Checking drafts
# --------------------------------------------------------------------------

def _facts(line: str):
    """Yield (kind, value) for every checkable fact on one line of a draft."""
    for m in ISO.finditer(line):
        yield "timestamp", m
    scrubbed = ISO.sub(" ", line)
    for email in EMAIL.findall(scrubbed):
        yield "email", email
    no_email = EMAIL.sub(" ", scrubbed)
    for ip in IPV4.findall(no_email):
        yield "ip", ip
    for d in DOMAIN.findall(no_email):
        if RESERVED.search(d):
            yield "domain", d
    for h in HOST.findall(no_email):
        if not TICKET_ID.match(h) and h.split("-")[0] not in NOT_HOSTS:
            yield "host", h
    for a in ASN.findall(no_email):
        yield "asn", a
    for m in EVENT_ID.finditer(no_email):
        yield "event_id", m.group(1)
    for m in ERROR_CODE.finditer(no_email):
        yield "error_code", m.group(1)
    for m in CLOCK.finditer(no_email):
        yield "time", m


def _grounded(kind: str, value, data: TicketData) -> bool:
    if kind == "timestamp":
        date, hh, mm, ss, zone = value.groups()
        t = _parse_utc(f"{date}T{hh}:{mm}:{ss or '00'}{zone or 'Z'}")
        return t in data.times if ss else t in data.minutes
    if kind == "time":
        return (int(value.group(1)) % 12, int(value.group(2))) in data.clock_times
    if kind == "ip":
        return value in data.ips
    if kind == "email":
        return value.lower() in data.emails
    if kind == "domain":
        return value.lower() in data.domains
    if kind == "host":
        return value.upper() in data.hosts
    if kind == "asn":
        return value in data.asns
    if kind == "event_id":
        return int(value) in data.event_ids | data.kb_event_ids
    if kind == "error_code":
        return int(value) in data.error_codes
    raise ValueError(kind)


def check_drafts(ticket_id: str, drafts_dir: Path | None = None, data_dir: Path = DATA_DIR) -> GroundingResult:
    drafts_dir = drafts_dir or OUTPUTS_DIR / ticket_id
    data = TicketData(ticket_id, data_dir)
    files = sorted(drafts_dir.glob("*.md")) if drafts_dir.exists() else []
    result = GroundingResult(ticket_id, [f.name for f in files])
    for f in files:
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), start=1):
            for kind, value in _facts(line):
                result.facts_checked += 1
                result.by_kind[kind] = result.by_kind.get(kind, 0) + 1
                if not _grounded(kind, value, data):
                    shown = value.group(0) if isinstance(value, re.Match) else value
                    result.ungrounded.append(Finding(f.name, n, kind, shown))
    return result


def format_result(r: GroundingResult) -> str:
    if not r.drafts:
        return f"{r.ticket_id}: no drafts found"
    kinds = ", ".join(f"{k} {v}" for k, v in sorted(r.by_kind.items()))
    head = f"{r.ticket_id}: {r.facts_checked} facts checked in {len(r.drafts)} drafts ({kinds})"
    if r.passed:
        return head + "\n  PASS: 0 invented facts"
    rows = [f"  {f.file}:{f.line}  {f.kind:<10} {f.value}" for f in r.ungrounded]
    return head + f"\n  FAIL: {len(r.ungrounded)} fact(s) not found in the ticket's data\n" + "\n".join(rows)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Check drafts for facts not in the ticket's data.")
    p.add_argument("ticket_id")
    p.add_argument("--drafts", type=Path, help="Folder of draft .md files (default outputs/<ticket>)")
    p.add_argument("--json", action="store_true", help="Print the result as JSON")
    args = p.parse_args(argv)
    r = check_drafts(args.ticket_id.upper(), args.drafts)
    print(json.dumps(r.to_dict(), indent=2) if args.json else format_result(r))
    return 0 if r.passed else 1


if __name__ == "__main__":
    sys.exit(main())
