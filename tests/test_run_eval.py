import pytest
import yaml

from evals.run_eval import (affirmative_claims, bold_spans, drop_sections, is_ui_label, keyword_hit, score_ticket, table_field, team_key,
                            words)
from partner_desk import REPO_ROOT
from partner_desk.matrix import load_matrix

KEY = yaml.safe_load((REPO_ROOT / "evals" / "answer_key.yaml").read_text(encoding="utf-8"))


@pytest.mark.parametrize("keyword, text, hit", [
    ("warn staff", "Today: warn all staff that IT never asks", True),          # run 2's wording
    ("warn staff", "warn the finance team and the rest of staff", False),        # too far apart
    ("remove the rule", "Remove the rules once sessions are revoked", True),     # plural
    ("impersonat", "a caller impersonating the help desk", True),               # prefix keyword
    ("Remove-InboxRule", "run Remove-InboxRule -Identity", True),
    ("reset the password", "the password reset page", False),                   # order matters
    ("remove the rule", "then remove rule x", True),                            # filler words optional (run 3)
    ("warn staff", "warn the finance team and the rest of staff", False),        # still not too loose
])
def test_keyword_hit(keyword, text, hit):
    assert keyword_hit(keyword, words(text)) is hit


@pytest.mark.parametrize("text, found", [
    ("The logs show no endpoint compromise.", False),
    ("We found nothing suggesting endpoint compromise.", False),
    ("Endpoint compromise would move this to Tactical Response.", False),
    ("If there is endpoint compromise, we escalate.", False),
    ("This looks like endpoint compromise on the laptop.", True),
])
def test_affirmative_claims_skip_negation_and_hypotheticals(text, found):
    assert bool(affirmative_claims("endpoint compromise", text)) is found


def test_dont_say_section_is_ignored():
    brief = "# Call brief\n\n## Purpose\nLock it.\n\n## Don't say\n- That no data was accessed.\n\n## Record\nx"
    kept = drop_sections(brief, ("don't say",))
    assert "no data was accessed" not in kept and "Lock it." in kept and "Record" in kept


def test_table_field_and_team_key():
    md = "| Field | Value |\n| --- | --- |\n| Owner | Security Operations / Tactical Response |\n| Severity | **High** |\n"
    teams = load_matrix().teams
    assert team_key(table_field(md, "Owner"), teams) == "tactical_response"
    assert team_key("Product Support", teams) == "product_support"
    assert team_key("Resolve in SOC Support", teams) == "soc_support"
    assert table_field(md, "Severity") == "High"


TRIAGE = "| Category | `business_email_compromise` |\n| Severity | Critical |\n"
ROUTING = "| Owner | SOC Support |\n| Outbound call | required |\n"
TECH = """**Subject:** Jordan's account: action needed today

Hi Ryan,

1. **Now:** revoke sessions and reset the password.
2. **Now:** review MFA methods.
3. **Now:** remove the rule.
4. **Now, at the same time:** finance should confirm bank details by phone.
5. **Today:** warn staff that we never ask for codes.

We reviewed the logs.
"""
OWNER = "**Subject:** Please check two payments today\n\nHello Priya,\n\nPlease phone each vendor to check the payments.\n"


@pytest.fixture
def drafts(tmp_path):
    for name, text in {"triage": TRIAGE, "routing": ROUTING, "partner_update_technician": TECH,
                       "partner_update_owner": OWNER, "call_brief": "# Call brief\n", "handoff": "# Handoff\n"}.items():
        (tmp_path / f"{name}.md").write_text(text, encoding="utf-8")
    return tmp_path


def test_a_good_set_of_drafts_passes(drafts):
    r = score_ticket("T-001", KEY["T-001"], drafts)
    assert r["pass"], {k: v for k, v in r["hard"].items() if not v["pass"]}
    assert all(v["pass"] for v in r["style"].values()), r["style"]


@pytest.mark.parametrize("file, old, new, check", [
    ("triage", "Critical", "High", "severity"),
    ("routing", "SOC Support", "Security Operations / Tactical Response", "route"),
    ("routing", "required", "optional", "call"),
    ("partner_update_technician", "review MFA methods", "check the account", "required_steps"),
    ("partner_update_owner", "check the payments.", "check the payments. No data was accessed.", "forbidden"),
])
def test_each_hard_failure_is_caught(drafts, file, old, new, check):
    p = drafts / f"{file}.md"
    p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    r = score_ticket("T-001", KEY["T-001"], drafts)
    assert not r["hard"][check]["pass"] and not r["pass"]


def test_missing_call_brief_fails_for_critical(drafts):
    (drafts / "call_brief.md").unlink()
    assert not score_ticket("T-001", KEY["T-001"], drafts)["hard"]["call"]["pass"]


@pytest.mark.parametrize("old, new, check", [
    ("Hi Ryan,", "Hi Ryan, you asked **is the attacker still in?**", "bold"),
    ("We reviewed the logs.", "SOC Support has taken no action.", "voice"),
    ("action needed today", "ACTION NEEDED NOW", "subject"),
    ("action needed today", "attacker back early Wednesday, revoke sessions now", "subject"),  # run 4
    ("We reviewed the logs.", "We reviewed the logs. " + "More detail here. " * 150, "tech_length"),
])
def test_style_problems_are_reported(drafts, old, new, check):
    p = drafts / "partner_update_technician.md"
    p.write_text(p.read_text(encoding="utf-8").replace(old, new), encoding="utf-8")
    r = score_ticket("T-001", KEY["T-001"], drafts)
    assert not r["style"][check]["pass"]
    assert r["pass"], "style problems are reported, not failed"


@pytest.mark.parametrize("line, allowed", [
    ("In the admin center, select **Revoke sessions**.", True),
    ("block sign-in for the user (**Account enabled** off).", True),
    ("1. **Now:** reset the password.", False),            # urgency label: allowed separately, not a UI label
    ("You asked **is the attacker still in the account?**", False),
    ("About the call: **you told us** someone phoned.", False),
    ("**Vendor payments.** Yes, check them.", False),       # bold lead-in, not on screen
    ("- **Authentication methods**", False),                # nothing around it to say it's on screen
])
def test_ui_labels(line, allowed):
    assert is_ui_label(bold_spans(line)[0]) is allowed


def test_step_given_only_as_a_command_counts():
    from evals.run_eval import keyword_hit
    from partner_desk.text import plain, words
    tech = "Then run `Remove-InboxRule -Mailbox x -Identity \"..\"` and re-check."
    assert keyword_hit("Remove-InboxRule", words(plain(tech.replace("`", " "))))


def test_hostnames_in_subjects_are_not_shouting():
    from evals.run_eval import shout_candidates
    assert "PVC" not in shout_candidates("Unknown tool on PVC-FD-02: action needed")
    assert "URGENT" in shout_candidates("URGENT: unknown tool on PVC-FD-02")


def test_questions_are_not_claims():
    from evals.run_eval import affirmative_claims
    assert affirmative_claims("false positive", "| Is it a false positive? | No. The logs show the macro. |") == []
    assert affirmative_claims("false positive", "This was a false positive.")
