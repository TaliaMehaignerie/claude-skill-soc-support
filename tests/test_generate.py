import json
import re

import pytest
import yaml

from partner_desk import DATA_DIR, REPO_ROOT
from partner_desk.generate import IPV4, generate
from partner_desk.scenarios import SCENARIOS
from partner_desk.synth import is_doc_ip


@pytest.fixture(scope="module")
def generated(tmp_path_factory):
    out = tmp_path_factory.mktemp("data")
    generate(seed=42, data_dir=out)
    return out


def test_same_seed_gives_identical_files(generated, tmp_path):
    generate(seed=42, data_dir=tmp_path)
    for path in generated.rglob("*.json*"):
        assert path.read_bytes() == (tmp_path / path.relative_to(generated)).read_bytes(), path


def test_committed_data_matches_seed_42(generated):
    """The logs in data/ must be exactly what `generate --seed 42` produces."""
    for path in generated.rglob("*.json*"):
        committed = DATA_DIR / path.relative_to(generated)
        assert committed.exists(), f"{committed} missing: run `uv run python -m partner_desk.generate`"
        assert committed.read_bytes() == path.read_bytes(), f"{committed} is stale: rerun the generator"


def test_different_seed_changes_noise_only(generated, tmp_path):
    generate(seed=7, data_dir=tmp_path)
    a = (generated / "logs/T-001/m365_audit.jsonl").read_text()
    b = (tmp_path / "logs/T-001/m365_audit.jsonl").read_text()
    assert a != b
    assert "jr.ap.archive@mailstore.example.com" in b    # the attack is fixed, not random


def _ticket(ticket_id):
    return json.loads((DATA_DIR / "tickets" / f"{ticket_id}.json").read_text(encoding="utf-8"))


def _all_logs(ticket_id):
    return "".join(p.read_text(encoding="utf-8") for p in (DATA_DIR / "logs" / ticket_id).glob("*.jsonl"))


@pytest.mark.parametrize("ticket_id", sorted(SCENARIOS))
def test_ticket_facts_appear_in_logs(ticket_id):
    """Every IP, email address and UTC time in the SOC finding must be backed by the logs."""
    finding = json.dumps(_ticket(ticket_id)["soc_finding"])
    logs = _all_logs(ticket_id)
    for ip in IPV4.findall(finding):
        assert ip in logs, ip
    for email in re.findall(r"[\w.]+@[\w.-]+\.example\.com", finding):
        assert email in logs, email
    for exact in re.findall(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z", finding):
        if exact != _ticket(ticket_id)["soc_finding"]["reported_at"]:
            assert exact in logs, exact


@pytest.mark.parametrize("ticket_id", sorted(SCENARIOS))
def test_ticket_is_created_after_its_logs(ticket_id):
    ticket = _ticket(ticket_id)
    assert SCENARIOS[ticket_id].WINDOW_END.strftime("%Y-%m-%dT%H:%M:%SZ") <= ticket["created_at"]
    assert set(ticket["log_sources"]) == set(SCENARIOS[ticket_id].SOURCES)


def test_answer_key_evidence_is_in_the_logs():
    key = yaml.safe_load((REPO_ROOT / "evals" / "answer_key.yaml").read_text(encoding="utf-8"))
    for ticket_id, entry in key.items():
        logs = _all_logs(ticket_id)
        for item in entry["key_evidence"]:
            assert str(item) in logs, f"{ticket_id}: {item}"


def test_every_ip_is_documented_and_safe():
    intel = json.loads((DATA_DIR / "ip_intel.json").read_text(encoding="utf-8"))
    for ticket_id in SCENARIOS:
        for ip in set(IPV4.findall(_all_logs(ticket_id))) - {"127.0.0.1"}:
            assert is_doc_ip(ip), ip
            assert ip in intel, ip


def test_answer_key_is_not_under_data():
    assert not list(DATA_DIR.rglob("answer_key*"))


def test_t001_endpoint_logs_are_clean():
    """T-001 is identity-only: nothing in the Windows logs should involve the attacker."""
    windows = (DATA_DIR / "logs/T-001/windows_security.jsonl").read_text(encoding="utf-8")
    assert "203.0.113.45" not in windows
    assert "7045" not in windows


def test_t002_history_supports_the_vpn_explanation():
    """T-002 is a false positive: the evidence for that has to be in the logs, not only in the story."""
    from datetime import datetime

    from partner_desk.scenarios import t002
    signins = [json.loads(line) for line in (DATA_DIR / "logs/T-002/entra_signins.jsonl").open(encoding="utf-8")]
    vpn = [e for e in signins if e["ipAddress"] in t002.VPN_IPS]
    assert {e["userPrincipalName"].split("@")[0] for e in vpn} == {t002.USER}, "only Noah uses the VPN"
    assert all(e["status"]["errorCode"] == 0 for e in vpn)
    days = sorted({e["createdDateTime"][:10] for e in vpn})
    span = datetime.fromisoformat(days[-1]) - datetime.fromisoformat(days[0])
    assert len(days) >= 10 and span.days >= 25, "the VPN shows up across the whole 30-day window"
    audit = (DATA_DIR / "logs/T-002/m365_audit.jsonl").read_text(encoding="utf-8")
    for op in ("New-InboxRule", "Set-InboxRule", "UpdateInboxRules", "Set-Mailbox"):
        assert op not in audit, f"{op} would muddy a false positive"


def test_t003_install_chain_and_partner_rmm():
    """T-003's evidence: a browser-launched installer, a 7045 service pointing at an unknown relay, and the
    partner's own RMM (TidePool) running everywhere, so 'is this your tool?' has an answer in the logs."""
    from partner_desk.scenarios import t003
    sec = [json.loads(line) for line in (DATA_DIR / "logs/T-003/windows_security.jsonl").open(encoding="utf-8")]
    system = [json.loads(line) for line in (DATA_DIR / "logs/T-003/windows_system.jsonl").open(encoding="utf-8")]
    installs = [e for e in system if e["EventID"] == 7045]
    assert len(installs) == 1 and installs[0]["Computer"] == t003.HOST
    assert t003.RELAY_HOST in installs[0]["EventData"]["ImagePath"]
    launch = next(e for e in sec if e["EventData"].get("NewProcessName") == t003.INSTALLER)
    assert launch["EventData"]["ParentProcessName"].endswith("msedge.exe")
    rmm_hosts = {e["Computer"] for e in system if e["EventData"].get("ServiceName") == "TidePoolAgent"}
    assert len(rmm_hosts) == 8, "the partner's RMM runs on every PC"
    other_hosts = {e["Computer"] for e in sec if "ScreenConnect" in json.dumps(e)}
    assert other_hosts == {t003.HOST}, "nothing shows the activity spreading"


def test_t004_replay_uses_the_stolen_session():
    """T-004's link between endpoint and identity: the replay sign-in reuses the session the stealer took."""
    from partner_desk.scenarios import t004
    signins = [json.loads(line) for line in (DATA_DIR / "logs/T-004/entra_signins.jsonl").open(encoding="utf-8")]
    replay = next(e for e in signins if e["ipAddress"] == t004.REPLAY_IP)
    same_session = [e for e in signins if e["sessionId"] == replay["sessionId"]]
    assert same_session[0]["createdDateTime"] == "2026-12-10T15:38:12Z", "the session began before the stealer ran"
    assert replay["mfaDetail"]["authMethod"] == "Previously satisfied" and replay["createdDateTime"] == "2026-12-15T09:12:44Z"
    assert len({e["sessionId"] for e in signins}) == len(signins) - len(same_session) + 1, "session IDs are unique"
    sec = (DATA_DIR / "logs/T-004/windows_security.jsonl").read_text(encoding="utf-8")
    assert "Cookies" in sec and "Login Data" in sec and t004.EXFIL_IP in sec


def test_t005_success_follows_the_report():
    """T-005: the brute force succeeds after the SOC's report, from the attacking IP, not the vendor's."""
    from partner_desk.scenarios import t005
    ev = [json.loads(line) for line in (DATA_DIR / "logs/T-005/windows_security.jsonl").open(encoding="utf-8")]
    reported = t005.REPORTED_AT.strftime("%Y-%m-%dT%H:%M:%SZ")
    fails = [e for e in ev if e["EventID"] == 4625 and e["EventData"]["IpAddress"] == t005.ATTACKER_IP]
    assert len(fails) == t005.FAILURES
    assert sum(e["TimeCreated"] < reported for e in fails) == 166, "matches the count in the ticket"
    rdp = [e for e in ev if e["EventID"] == 4624 and e["EventData"].get("LogonType") == 10]
    assert {e["EventData"]["IpAddress"] for e in rdp} == {t005.ATTACKER_IP, t005.VENDOR_IP}
    attacker_rdp = [e for e in rdp if e["EventData"]["IpAddress"] == t005.ATTACKER_IP]
    assert len(attacker_rdp) == 1 and attacker_rdp[0]["TimeCreated"] > reported
    assert attacker_rdp[0]["EventData"]["TargetUserName"] == t005.VENDOR_ACCOUNT
    assert [e["EventData"]["TargetUserName"] for e in ev if e["EventID"] == 4720] == [t005.NEW_ACCOUNT]
    assert [e["EventData"]["MemberName"] for e in ev if e["EventID"] == 4732] == [f"SPI-SRV-01\\{t005.NEW_ACCOUNT}"]


def test_t006_persistence_still_fires_behind_isolation():
    """T-006: the scheduled task the SOC report doesn't mention keeps relaunching the payload, and isolation
    blocks every call home. Diane's sign-ins show nothing from the payload host."""
    from partner_desk.scenarios import t006
    ev = [json.loads(line) for line in (DATA_DIR / "logs/T-006/windows_security.jsonl").open(encoding="utf-8")]
    isolated = t006.ISOLATED.strftime("%Y-%m-%dT%H:%M:%SZ")
    after = [e for e in ev if e["Computer"] == t006.HOST and e["TimeCreated"] > isolated]
    assert {e["EventID"] for e in after} == {4688, 5157}, "only the task's relaunches and blocked connections"
    assert sum(e["EventID"] == 5157 for e in after) >= 12
    assert [e["EventData"]["TaskName"] for e in ev if e["EventID"] == 4698] == [t006.TASK_NAME]
    ticket = _ticket("T-006")
    assert "OneDriveSyncHelper" not in json.dumps(ticket), "the report doesn't mention the task"
    signins = (DATA_DIR / "logs/T-006/entra_signins.jsonl").read_text(encoding="utf-8")
    assert t006.PAYLOAD_IP not in signins


def test_t007_silence_starts_at_the_config_change():
    """T-007: the firewall goes quiet right after the partner's admin edits the syslog port; other sources don't."""
    from partner_desk.scenarios import t007
    fw = [json.loads(line) for line in (DATA_DIR / "logs/T-007/firewall_syslog.jsonl").open(encoding="utf-8")]
    assert fw[-1]["timestamp"] == "2026-12-14T23:42:03Z" == _ticket("T-007")["soc_finding"]["summary"].split("at ")[-1][:20]
    change = fw[-2]
    assert "port[514->5140]" in change["message"] and change["user"] == t007.ADMIN and change["src_ip"] == t007.MSP_IP
    for source in ("windows_security", "entra_signins"):
        times = [json.loads(line).get("TimeCreated") or json.loads(line).get("createdDateTime")
                 for line in (DATA_DIR / f"logs/T-007/{source}.jsonl").open(encoding="utf-8")]
        assert max(times) > "2026-12-17", f"{source} keeps arriving after the firewall goes quiet"
