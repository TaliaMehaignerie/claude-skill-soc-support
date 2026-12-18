"""Core tool functions, shared by the MCP server and the eval runner.

Every function returns plain JSON-serializable data and raises ToolError
with a message the model can act on. Nothing here reads evals/ (the answer
key) and nothing sends anything: save_draft only writes local files.
"""

from __future__ import annotations

import ipaddress
import json
import re
from datetime import datetime, timezone
from pathlib import Path

from partner_desk import DATA_DIR, OUTPUTS_DIR
from partner_desk.matrix import load_matrix
from partner_desk.text import WORD_LIMITS, word_count

TICKETS_DIR = DATA_DIR / "tickets"
LOGS_DIR = DATA_DIR / "logs"
KB_DIR = DATA_DIR / "kb"
IP_INTEL_PATH = DATA_DIR / "ip_intel.json"

DEFAULT_LIMIT = 200
MAX_LIMIT = 500
TICKET_ID = re.compile(r"^T-\d{3}$")

DRAFT_TYPES = {
    "triage": "Triage record: severity, category, confidence, evidence with source and timestamp.",
    "routing": "Routing decision: owning team and why, or 'resolve in SOC Support'.",
    "partner_update_technician": "Partner update for the MSP technician.",
    "partner_update_owner": "Partner update for the client's business owner.",
    "call_brief": "Call-prep brief (High and Critical tickets only).",
    "handoff": "Handoff note: status, open actions with owners, next check time, risks.",
}


class ToolError(ValueError):
    """A problem with the tool call that the caller can fix."""


# --------------------------------------------------------------------------
# helpers
# --------------------------------------------------------------------------

def _check_ticket_id(ticket_id: str) -> str:
    ticket_id = ticket_id.strip().upper()
    if not TICKET_ID.match(ticket_id):
        raise ToolError(f"Invalid ticket ID {ticket_id!r}. Use the form T-001.")
    if not (TICKETS_DIR / f"{ticket_id}.json").exists():
        raise ToolError(f"No ticket {ticket_id}. Call list_queue to see the open tickets.")
    return ticket_id


def _load_ticket(ticket_id: str) -> dict:
    return json.loads((TICKETS_DIR / f"{ticket_id}.json").read_text(encoding="utf-8"))


def _parse_time(value: str, name: str) -> datetime:
    try:
        dt = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
    except ValueError:
        raise ToolError(f"{name} {value!r} is not an ISO 8601 time, e.g. 2026-12-08T13:00:00Z.") from None
    return dt if dt.tzinfo else dt.replace(tzinfo=timezone.utc)


def _event_time(event: dict) -> datetime:
    raw = event.get("createdDateTime") or event.get("CreationTime") or event.get("TimeCreated") or event.get("timestamp")
    return datetime.fromisoformat(raw.replace("Z", "+00:00"))


def _event_users(event: dict) -> set[str]:
    data = event.get("EventData", {})
    names = {event.get("userPrincipalName"), event.get("UserId"), event.get("user"),
             data.get("TargetUserName"), data.get("SubjectUserName")}
    out = set()
    for n in filter(None, names):
        n = n.lower()
        out.add(n)
        out.add(n.split("@")[0])
    return out


def _event_ips(event: dict) -> set[str]:
    data = event.get("EventData", {})
    return {ip for ip in (event.get("ipAddress"), event.get("ClientIP"), data.get("IpAddress"), data.get("DestAddress"),
                          event.get("src_ip"), event.get("dst_ip"))
            if ip}


# --------------------------------------------------------------------------
# tools
# --------------------------------------------------------------------------

def list_queue(status: str | None = None) -> list[dict]:
    """Ticket summaries, oldest first. Optional status filter (e.g. 'open')."""
    out = []
    for path in sorted(TICKETS_DIR.glob("T-*.json")):
        t = json.loads(path.read_text(encoding="utf-8"))
        if status and t.get("status", "").lower() != status.lower():
            continue
        out.append({
            "id": t["id"], "status": t["status"], "created_at": t["created_at"], "channel": t["channel"],
            "subject": t["subject"], "partner": t["partner"]["msp_name"], "client": t["client"]["name"],
        })
    return sorted(out, key=lambda t: t["created_at"])


def get_ticket(ticket_id: str) -> dict:
    """The full ticket: partner message, SOC finding and the log sources available."""
    return _load_ticket(_check_ticket_id(ticket_id))


def query_logs(
    ticket_id: str,
    source: str,
    user: str | None = None,
    host: str | None = None,
    ip: str | None = None,
    start: str | None = None,
    end: str | None = None,
    event_ids: list[int] | None = None,
    operations: list[str] | None = None,
    limit: int = DEFAULT_LIMIT,
) -> dict:
    """Matching events from one log source of one ticket, oldest first."""
    ticket_id = _check_ticket_id(ticket_id)
    sources = _load_ticket(ticket_id)["log_sources"]
    if source not in sources:
        raise ToolError(f"{ticket_id} has no source {source!r}. Available: {', '.join(sources)}.")
    if not 1 <= limit <= MAX_LIMIT:
        raise ToolError(f"limit must be between 1 and {MAX_LIMIT}.")
    t_start = _parse_time(start, "start") if start else None
    t_end = _parse_time(end, "end") if end else None
    user_l = user.strip().lower() if user else None
    host_l = host.strip().lower() if host else None
    ops = {o.lower() for o in operations} if operations else None
    ids = set(event_ids) if event_ids else None

    matches = []
    with (LOGS_DIR / ticket_id / f"{source}.jsonl").open(encoding="utf-8") as f:
        for line in f:
            e = json.loads(line)
            when = _event_time(e)
            if t_start and when < t_start or t_end and when >= t_end:
                continue
            if user_l and user_l not in _event_users(e):
                continue
            if host_l and (e.get("Computer") or e.get("host") or "").lower() != host_l:
                continue
            if ip and ip.strip() not in _event_ips(e):
                continue
            if ids and e.get("EventID") not in ids:
                continue
            if ops and (e.get("Operation") or "").lower() not in ops:
                continue
            matches.append(e)

    returned = matches[:limit]
    result = {"ticket_id": ticket_id, "source": source, "total_matches": len(matches),
              "returned": len(returned), "truncated": len(matches) > limit, "events": returned}
    if result["truncated"]:
        result["note"] = (f"Showing the first {limit} of {len(matches)} matches. "
                          "Narrow the query (user, ip, time range, event_ids, operations) to see the rest.")
    return result


def enrich_ip(ip: str) -> dict:
    """Location, ASN, organization and tags (vpn, hosting, residential, mobile, business, tor) for an IP."""
    ip = ip.strip()
    try:
        ipaddress.ip_address(ip)
    except ValueError:
        raise ToolError(f"{ip!r} is not an IP address.") from None
    intel = json.loads(IP_INTEL_PATH.read_text(encoding="utf-8"))
    if ip not in intel:
        return {"ip": ip, "found": False, "note": "No intelligence for this IP. Do not guess its owner or location."}
    return {"ip": ip, "found": True, **intel[ip]}


_WORD = re.compile(r"[a-z0-9][a-z0-9-]+")
_STOP = {"the", "and", "for", "how", "what", "with", "from", "that", "this", "are", "can", "you", "our", "not",
         "into", "out", "was", "has", "have", "does", "why", "when", "who", "use", "a", "an", "to", "of", "in", "on"}


def _terms(text: str) -> list[str]:
    return [w for w in _WORD.findall(text.lower()) if w not in _STOP]


def search_kb(query: str, top_k: int = 3) -> list[dict]:
    """The top KB articles for a query, each with title, file name and best-matching excerpt."""
    q = set(_terms(query))
    if not q:
        raise ToolError("Query has no searchable words.")
    scored = []
    for path in sorted(KB_DIR.glob("*.md")):
        text = path.read_text(encoding="utf-8")
        title = next((l[2:].strip() for l in text.splitlines() if l.startswith("# ")), path.stem)
        body_terms = _terms(text)
        title_terms = set(_terms(title))
        score = sum(body_terms.count(t) for t in q) + 3 * len(q & title_terms)
        if score == 0:
            continue
        paras = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip() and not p.startswith("# ")]
        best = max(paras, key=lambda p: len(q & set(_terms(p))), default="")
        excerpt = best if len(best) <= 400 else best[:400].rsplit(" ", 1)[0] + " ..."
        scored.append({"article": path.name, "title": title, "score": score, "excerpt": excerpt})
    scored.sort(key=lambda r: (-r["score"], r["article"]))
    return scored[:top_k]


def get_kb_article(article: str) -> dict:
    """The full text of one KB article, by the file name search_kb returned."""
    name = Path(article).name
    path = KB_DIR / name
    if not name.endswith(".md") or not path.exists():
        raise ToolError(f"No KB article {article!r}. Use a file name from search_kb.")
    return {"article": name, "text": path.read_text(encoding="utf-8")}


def get_escalation_matrix() -> dict:
    """The severity rubric, routing rules, outbound-call rules and partner commitments."""
    return load_matrix().model_dump()


def save_draft(ticket_id: str, draft_type: str, content: str) -> dict:
    """Save a draft for human review in outputs/<ticket>/. Never sends anything."""
    ticket_id = _check_ticket_id(ticket_id)
    if draft_type not in DRAFT_TYPES:
        raise ToolError(f"Unknown draft_type {draft_type!r}. Use one of: {', '.join(DRAFT_TYPES)}.")
    if not content.strip():
        raise ToolError("Draft content is empty.")
    out_dir = OUTPUTS_DIR / ticket_id
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{draft_type}.md"
    existed = path.exists()
    path.write_text(content.rstrip() + "\n", encoding="utf-8", newline="\n")
    result = {"saved": True, "sent": False, "path": f"outputs/{ticket_id}/{draft_type}.md", "overwrote": existed,
              "word_count": word_count(content),
              "note": "Saved as a draft for human review. Nothing was sent to anyone."}
    limit = WORD_LIMITS.get(draft_type)
    if limit:
        result["word_limit"] = limit
        if result["word_count"] > limit:
            result["note"] += f" Over the {limit}-word limit by {result['word_count'] - limit}: shorten it and save again."
    return result
