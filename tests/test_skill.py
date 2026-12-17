import re

import yaml

from partner_desk import REPO_ROOT, tools
from partner_desk.mcp_server import mcp

SKILL_DIR = REPO_ROOT / "skills" / "partner-incident-comms"
SKILL = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")


def test_frontmatter():
    _, front, _ = SKILL.split("---", 2)
    meta = yaml.safe_load(front)
    assert meta["name"] == "partner-incident-comms"
    assert 50 < len(meta["description"]) <= 1024


def test_draft_types_match_save_draft():
    in_skill = set(re.findall(r"^\s*\| `(\w+)` \|", SKILL, flags=re.M))
    assert in_skill == set(tools.DRAFT_TYPES)


def test_every_template_named_in_the_skill_exists():
    for name in set(re.findall(r"`(\w+\.md)`", SKILL)):
        assert (SKILL_DIR / "templates" / name).exists(), name


def test_every_tool_named_in_the_skill_exists():
    import asyncio
    names = {t.name for t in asyncio.run(mcp.list_tools())}
    for tool in set(re.findall(r"`(\w+)`", SKILL)) & {n for n in dir(tools) if not n.startswith("_")}:
        assert tool in names, tool


def test_skill_contains_no_scenario_specifics():
    """The Skill must not leak any ticket's facts into the model's instructions."""
    import json
    from zoneinfo import ZoneInfo

    from evals.grounding import EMAIL, HOST, IPV4, _parse_utc
    from evals.run_claude_code import skill_bundle
    bundle = skill_bundle()
    key = yaml.safe_load((REPO_ROOT / "evals" / "answer_key.yaml").read_text(encoding="utf-8"))
    for ticket_path in sorted((REPO_ROOT / "data" / "tickets").glob("T-*.json")):
        ticket = json.loads(ticket_path.read_text(encoding="utf-8"))
        logs = "".join(p.read_text(encoding="utf-8") for p in (REPO_ROOT / "data" / "logs" / ticket["id"]).glob("*.jsonl"))
        text = json.dumps(ticket) + logs
        banned = set(IPV4.findall(text)) - {"127.0.0.1"} | set(EMAIL.findall(text)) | set(HOST.findall(logs))
        banned |= {n.split()[0] for n in re.findall(r'"userDisplayName": "([^"]+)"', logs)}
        banned |= {ticket["partner"]["contact_name"].split()[0], ticket["partner"]["msp_name"], ticket["client"]["name"]}
        tz = ZoneInfo(ticket["client"]["timezone"])
        for item in key.get(ticket["id"], {}).get("key_evidence", []):
            item = str(item)
            banned.add(item)
            if re.fullmatch(r"\d{4}-\d{2}-\d{2}T\S+", item):
                local = _parse_utc(item).astimezone(tz)
                banned.add(f"{local.hour % 12 or 12}:{local.minute:02d}")
        leaked = sorted(b for b in banned if b and b in bundle)
        assert not leaked, f"{ticket['id']} specifics in the Skill: {leaked}"
