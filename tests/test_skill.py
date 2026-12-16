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
