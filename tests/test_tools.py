import asyncio

import pytest

from partner_desk import tools
from partner_desk.tools import ToolError

ATTACKER = "203.0.113.45"


# --- list_queue / get_ticket ----------------------------------------------

def test_list_queue_has_t001():
    q = tools.list_queue()
    assert any(t["id"] == "T-001" for t in q)
    assert tools.list_queue(status="closed") == []


def test_get_ticket_never_includes_answers():
    t = tools.get_ticket("t-001")
    assert t["id"] == "T-001"
    for leaked in ("severity", "route", "required_steps", "category"):
        assert leaked not in t


@pytest.mark.parametrize("bad", ["../evals/answer_key", "T-1", "T-999", "answer_key"])
def test_get_ticket_rejects_bad_ids(bad):
    with pytest.raises(ToolError):
        tools.get_ticket(bad)


# --- query_logs -------------------------------------------------------------

def test_unfiltered_audit_query_is_truncated_at_default_limit():
    r = tools.query_logs("T-001", "m365_audit")
    assert r["truncated"] and r["returned"] == 200 and r["total_matches"] > 200
    assert "Narrow the query" in r["note"]


def test_attacker_activity_by_ip():
    r = tools.query_logs("T-001", "entra_signins", ip=ATTACKER)
    assert r["total_matches"] == 14          # 11 failed prompts, approval, OWA, overnight reuse
    assert not r["truncated"]
    codes = [e["status"]["errorCode"] for e in r["events"]]
    assert codes.count(500121) == 11


def test_inbox_rule_by_operation_and_user():
    r = tools.query_logs("T-001", "m365_audit", user="jordan.reyes", operations=["new-inboxrule"])
    assert r["total_matches"] == 1
    params = {p["Name"]: p["Value"] for p in r["events"][0]["Parameters"]}
    assert params["ForwardTo"] == "jr.ap.archive@mailstore.example.com"
    # the other New-InboxRule belongs to someone else and is harmless
    both = tools.query_logs("T-001", "m365_audit", operations=["New-InboxRule"])
    assert both["total_matches"] == 2


def test_time_range_is_start_inclusive_end_exclusive():
    r = tools.query_logs("T-001", "entra_signins", ip=ATTACKER,
                         start="2026-12-09T08:15:33Z", end="2026-12-09T08:15:34Z")
    assert r["total_matches"] == 1
    r = tools.query_logs("T-001", "entra_signins", ip=ATTACKER, end="2026-12-09T08:15:33Z")
    assert r["total_matches"] == 13


def test_windows_filters():
    r = tools.query_logs("T-001", "windows_security", host="hla-ws-04", event_ids=[4624])
    assert r["total_matches"] > 0
    assert all(e["Computer"] == "HLA-WS-04" and e["EventID"] == 4624 for e in r["events"])
    assert tools.query_logs("T-001", "windows_security", ip=ATTACKER)["total_matches"] == 0


def test_query_logs_errors():
    with pytest.raises(ToolError, match="Available"):
        tools.query_logs("T-001", "firewall_syslog")
    with pytest.raises(ToolError, match="ISO 8601"):
        tools.query_logs("T-001", "entra_signins", start="yesterday")
    with pytest.raises(ToolError):
        tools.query_logs("T-001", "entra_signins", limit=0)


# --- enrich_ip ------------------------------------------------------------

def test_enrich_ip():
    r = tools.enrich_ip(ATTACKER)
    assert r["found"] and "hosting" in r["tags"] and r["asn"] == "AS64500"
    assert tools.enrich_ip("192.0.2.200")["found"] is False
    with pytest.raises(ToolError):
        tools.enrich_ip("not-an-ip")


# --- search_kb / get_kb_article ---------------------------------------------

@pytest.fixture
def kb(tmp_path, monkeypatch):
    (tmp_path / "remove-inbox-rule.md").write_text(
        "# Remove a malicious inbox rule\n\nOpen Exchange admin.\n\nFind the inbox rule that forwards mail "
        "externally and remove the rule.\n", encoding="utf-8")
    (tmp_path / "release-isolation.md").write_text(
        "# Release host isolation\n\nIn the portal, select the host and release isolation.\n", encoding="utf-8")
    monkeypatch.setattr(tools, "KB_DIR", tmp_path)
    return tmp_path


def test_search_kb_ranks_and_excerpts(kb):
    r = tools.search_kb("how to remove a forwarding inbox rule")
    assert r[0]["article"] == "remove-inbox-rule.md"
    assert "remove the rule" in r[0]["excerpt"]
    assert tools.search_kb("isolation")[0]["title"] == "Release host isolation"
    assert tools.search_kb("kubernetes") == []


def test_get_kb_article(kb):
    assert "Exchange admin" in tools.get_kb_article("remove-inbox-rule.md")["text"]
    with pytest.raises(ToolError):
        tools.get_kb_article("../../evals/answer_key.yaml")


# --- matrix / save_draft ----------------------------------------------------

def test_get_escalation_matrix():
    m = tools.get_escalation_matrix()
    assert m["severity_levels"][0]["level"] == "Critical"
    assert "business_email_compromise" in m["categories"]


def test_save_draft(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "OUTPUTS_DIR", tmp_path)
    r = tools.save_draft("T-001", "triage", "# Triage\n\nSeverity: Critical")
    assert r == {**r, "saved": True, "sent": False, "overwrote": False}
    assert (tmp_path / "T-001" / "triage.md").read_text(encoding="utf-8").startswith("# Triage")
    assert tools.save_draft("T-001", "triage", "v2")["overwrote"] is True


def test_save_draft_reports_word_count_and_limit(tmp_path, monkeypatch):
    monkeypatch.setattr(tools, "OUTPUTS_DIR", tmp_path)
    r = tools.save_draft("T-001", "partner_update_owner", "**Subject:** Hi\n\nPlease check `two` payments.")
    assert (r["word_count"], r["word_limit"]) == (6, 250) and "Over" not in r["note"]
    long = tools.save_draft("T-001", "partner_update_owner", "word " * 260)
    assert "Over the 250-word limit by 10" in long["note"]
    assert "word_limit" not in tools.save_draft("T-001", "triage", "# Triage")


@pytest.mark.parametrize("ticket, kind, content", [
    ("T-001", "email_to_partner", "x"),
    ("T-001", "triage", "   "),
    ("../outputs", "triage", "x"),
])
def test_save_draft_rejects(tmp_path, monkeypatch, ticket, kind, content):
    monkeypatch.setattr(tools, "OUTPUTS_DIR", tmp_path)
    with pytest.raises(ToolError):
        tools.save_draft(ticket, kind, content)


# --- MCP server ---------------------------------------------------------------

def test_mcp_server_exposes_every_tool():
    from partner_desk.mcp_server import mcp
    names = {t.name for t in asyncio.run(mcp.list_tools())}
    assert names == {"list_queue", "get_ticket", "query_logs", "enrich_ip", "search_kb", "get_kb_article",
                     "get_escalation_matrix", "save_draft"}


def test_mcp_call_round_trip():
    from partner_desk.mcp_server import mcp
    result = asyncio.run(mcp.call_tool("enrich_ip", {"ip": ATTACKER}))
    assert "Northvale Cloud Hosting" in str(result)


def test_mcp_errors_reach_the_model():
    from partner_desk.mcp_server import mcp
    from mcp.server.mcpserver.exceptions import ToolError as SdkToolError
    with pytest.raises(SdkToolError, match="Use the form T-001"):
        asyncio.run(mcp.call_tool("get_ticket", {"ticket_id": "../evals/answer_key"}))
