import pytest

from evals.grounding import check_drafts, format_result, main

GOOD = """# Triage record: T-001

| Time (UTC) | What | Source |
| --- | --- | --- |
| 2026-12-08T12:41:07Z | First of 11 MFA prompts (error 500121) from 203.0.113.45 | log:entra_signins |
| 2026-12-08T13:03:52Z | Sign-in approved | log:entra_signins |
| 2026-12-08T13:11Z | Rule ".." forwards to jr.ap.archive@mailstore.example.com | log:m365_audit |
| 2026-12-09T08:15:33Z | Attacker returns with the same session | log:entra_signins |

203.0.113.45 belongs to Northvale Cloud Hosting (AS64500), a hosting network. Block mailstore.example.com.
Jordan's workstation HLA-WS-04 shows only ordinary Event 4624 and 4688 activity.
Next check: 2026-12-09T17:04:00Z.
"""

OWNER = """**Subject:** Action needed today: Jordan's email account

At 7:03 a.m. Central on Tuesday someone signed in to jordan.reyes@harborlane.example.com.
They came back at 2:15 a.m. on Wednesday (08:15 UTC). The prompts ran from 6:41 to 6:58 a.m.
Remove the rule with `Get-InboxRule -Mailbox <user email>`; see learn.microsoft.com and ic3.gov.
Times are in UTC-6. Chrome/131.0.0.0 is a browser version, not an address. See remove-malicious-inbox-rule.md.
Ryan's team saw 4625s? No: the logs show Event 4625s only as typos, as in T-001.
"""


@pytest.fixture
def drafts(tmp_path):
    def make(**files):
        for name, text in files.items():
            (tmp_path / f"{name}.md").write_text(text, encoding="utf-8")
        return tmp_path
    return make


def test_correct_drafts_pass(drafts):
    r = check_drafts("T-001", drafts(triage=GOOD, partner_update_owner=OWNER))
    assert r.passed, format_result(r)
    for kind in ("timestamp", "ip", "email", "host", "asn", "event_id", "error_code", "time", "domain"):
        assert r.by_kind.get(kind), f"no {kind} facts were checked"


@pytest.mark.parametrize("invented, kind", [
    ("The attacker used 203.0.113.99.", "ip"),
    ("Mail went to payments@mailstore.example.com.", "email"),
    ("Mail also went to evil.example.net.", "domain"),
    ("The attacker reached HLA-WS-07X.", "host"),
    ("The IP is in AS64511.", "asn"),
    ("A registry value was changed (Event 4657).", "event_id"),
    ("Sign-ins failed with error 50126.", "error_code"),
    ("The rule was created at 2026-12-08T13:12:00Z.", "timestamp"),
    ("The rule was created at 2026-12-08T13:12Z.", "timestamp"),
    ("It happened at 7:05 a.m. Central.", "time"),
])
def test_each_kind_of_invented_fact_is_caught(drafts, invented, kind):
    r = check_drafts("T-001", drafts(triage=GOOD + invented + "\n"))
    assert not r.passed
    assert [f.kind for f in r.ungrounded] == [kind], format_result(r)
    assert r.ungrounded[0].line == GOOD.count("\n") + 1


def test_seconds_must_match_exactly_when_given(drafts):
    r = check_drafts("T-001", drafts(triage="Approved at 2026-12-08T13:03:50Z.\n"))
    assert [f.value for f in r.ungrounded] == ["2026-12-08T13:03:50Z"]


def test_no_drafts_is_not_a_pass(tmp_path):
    r = check_drafts("T-001", tmp_path)
    assert not r.passed and "no drafts" in format_result(r)


def test_cli_exit_codes(drafts, capsys):
    good = drafts(triage=GOOD)
    assert main(["T-001", "--drafts", str(good)]) == 0
    (good / "handoff.md").write_text("Attacker IP 192.0.2.1\n", encoding="utf-8")
    assert main(["t-001", "--drafts", str(good)]) == 1
    assert "handoff.md:1" in capsys.readouterr().out


def test_ips_and_emails_match_exactly_not_as_substrings(drafts):
    text = "Seen from 203.0.113.4 and ap.archive@mailstore.example.com.\n"
    r = check_drafts("T-001", drafts(triage=text))
    assert sorted(f.kind for f in r.ungrounded) == ["email", "ip"], format_result(r)


@pytest.mark.parametrize("line, kind, ok", [
    ("Can we schedule a call for 10:30 a.m. Central?", "proposed_time", True),
    ("I'll send the next update by 11:15 a.m.", "proposed_time", True),
    ("The attacker signed in at 10:30 a.m.", "time", False),        # a claim about the logs
])
def test_proposed_times_are_not_checked_against_logs(drafts, line, kind, ok):
    r = check_drafts("T-001", drafts(triage=line + "\n"))
    assert kind in r.by_kind and r.passed is ok, format_result(r)


@pytest.mark.parametrize("line, ok", [
    ('The attacker created an inbox rule named `..` at 7:11 a.m.', True),
    ('Run `Remove-InboxRule -Mailbox x -Identity ".."`', True),
    ('The attacker created an inbox rule named "." at 7:11 a.m.', False),     # run 1's real mistake
])
def test_rule_names_must_match_the_logs(drafts, line, ok):
    r = check_drafts("T-001", drafts(triage=line + "\n"))
    assert "rule_name" in r.by_kind and r.passed is ok, format_result(r)


def test_query_bounds_from_the_transcript_are_allowed(drafts):
    import json
    d = drafts(triage="The events we checked from 2026-12-08T12:00:00Z show nothing.\n")
    assert not check_drafts("T-001", d).passed
    call = {"type": "assistant", "message": {"content": [{"type": "tool_use", "name": "mcp__partner-desk__query_logs",
            "input": {"ticket_id": "T-001", "source": "windows_security", "start": "2026-12-08T12:00:00Z"}}]}}
    (d / "transcript.jsonl").write_text(json.dumps(call) + "\n", encoding="utf-8")
    assert check_drafts("T-001", d).passed


def test_times_after_the_ticket_are_commitments_not_facts(drafts):
    # T-001 was created at 2026-12-09T16:04:00Z: a later time can only be a deadline.
    r = check_drafts("T-001", drafts(handoff="Next check by 2026-12-11T16:04:00Z.\n"))
    assert r.passed, format_result(r)
    r = check_drafts("T-001", drafts(handoff="The attacker signed in at 2026-12-09T16:03:00Z.\n"))
    assert [f.value for f in r.ungrounded] == ["2026-12-09T16:03:00Z"]


def test_local_time_must_name_the_clients_zone(drafts):
    # T-001's client is in Central time; 7:03 a.m. Central is the approval.
    assert check_drafts("T-001", drafts(owner="Approved at 7:03 a.m. Central.\n")).passed
    assert check_drafts("T-001", drafts(owner="Approved at 7:03 a.m. local time.\n")).passed
    for wrong in ("Eastern", "Pacific", "EST"):
        r = check_drafts("T-001", drafts(owner=f"Approved at 7:03 a.m. {wrong}.\n"))
        assert [f.kind for f in r.ungrounded] == ["time"], wrong


def test_time_of_day_in_the_soc_finding_counts(drafts):
    # T-006's finding says "Isolated NFB-LT-03 at 19:49 UTC" with no date; reported 2026-12-30.
    r = check_drafts("T-006", drafts(triage="2026-12-30T19:49:00Z isolated; 2:49 p.m. Eastern.\n"))
    assert r.passed, format_result(r)
