"""Rebuild every synthetic log file and data/ip_intel.json from a seed.

    uv run python -m partner_desk.generate --seed 42

Tickets (data/tickets/*.json) are hand-written and are not touched. The same
seed always produces byte-identical output.
"""

from __future__ import annotations

import argparse
import json
import random
import re
from pathlib import Path

from partner_desk import DATA_DIR
from partner_desk.scenarios import SCENARIOS
from partner_desk.synth import event_time, is_doc_ip

# Not preceded by "/" so version strings like "Chrome/131.0.0.0" in user agents don't count as IPs.
IPV4 = re.compile(r"(?<![/\w.])(?:\d{1,3}\.){3}\d{1,3}(?!\w|\.\d)")  # a sentence-ending "." is fine
DOMAIN = re.compile(r"@([A-Za-z0-9.-]+)|https?://([A-Za-z0-9.-]+)")


def _check_safe(ticket_id: str, events: list[dict], intel: dict) -> None:
    text = json.dumps(events)
    for ip in set(IPV4.findall(text)):
        if ip == "127.0.0.1":
            continue
        if not is_doc_ip(ip):
            raise ValueError(f"{ticket_id}: {ip} is not in a documentation range")
        if ip not in intel:
            raise ValueError(f"{ticket_id}: {ip} appears in logs but has no IP intelligence entry")
    for m in DOMAIN.finditer(text):
        host = (m.group(1) or m.group(2)).lower()
        if not (host == "example.com" or host.endswith(".example.com")):
            raise ValueError(f"{ticket_id}: domain {host} is not under example.com")


def generate(seed: int = 42, data_dir: Path = DATA_DIR) -> list[Path]:
    written: list[Path] = []
    intel: dict[str, dict] = {}

    for ticket_id, scenario in sorted(SCENARIOS.items()):
        for ip, info in scenario.IP_INTEL.items():
            if ip in intel and intel[ip] != info:
                raise ValueError(f"{ip} has conflicting IP intelligence across scenarios")
            intel[ip] = info

    for ticket_id, scenario in sorted(SCENARIOS.items()):
        rng = random.Random(f"{seed}:{ticket_id}")
        logs = scenario.generate(rng)
        out_dir = data_dir / "logs" / ticket_id
        out_dir.mkdir(parents=True, exist_ok=True)
        for source in scenario.SOURCES:
            events = sorted(logs[source], key=event_time)
            _check_safe(ticket_id, events, intel)
            path = out_dir / f"{source}.jsonl"
            with path.open("w", encoding="utf-8", newline="\n") as f:
                for event in events:
                    f.write(json.dumps(event, ensure_ascii=False) + "\n")
            written.append(path)

    intel_path = data_dir / "ip_intel.json"
    with intel_path.open("w", encoding="utf-8", newline="\n") as f:
        json.dump(dict(sorted(intel.items())), f, indent=2, ensure_ascii=False)
        f.write("\n")
    written.append(intel_path)
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    for path in generate(args.seed):
        lines = sum(1 for _ in path.open(encoding="utf-8")) if path.suffix == ".jsonl" else None
        print(f"wrote {path.relative_to(DATA_DIR.parent)}" + (f"  ({lines} events)" if lines is not None else ""))


if __name__ == "__main__":
    main()
