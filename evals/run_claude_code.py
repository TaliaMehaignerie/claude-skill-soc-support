"""Run one ticket through a fresh, sandboxed Claude Code session (no API key needed).

    uv run python -m evals.run_claude_code T-001     # finds the Claude Code CLI itself
    uv run python -m evals.run_claude_code T-001 --claude "<path to claude.exe>"

The session:
- starts with no memory of any other conversation;
- has no built-in tools (no file reading, no shell, no web), so it cannot see
  the answer key, gold updates or anything else in the repo;
- connects only the partner-desk MCP server, whose tools are auto-approved;
- gets the Skill and its templates as instructions.

Drafts land in outputs/<ticket>/ through save_draft. The full transcript is
saved to outputs/<ticket>/transcript.jsonl.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from partner_desk import OUTPUTS_DIR, REPO_ROOT
from evals.redact import redact_file

def find_claude() -> str | None:
    """The CLI on PATH, else the newest one bundled with the VS Code extension (its folder name changes on every update)."""
    if found := shutil.which("claude"):
        return found
    def version(p: Path) -> tuple[int, ...]:
        m = re.search(r"claude-code-(\d+)\.(\d+)\.(\d+)", str(p))
        return tuple(map(int, m.groups())) if m else (0,)
    candidates = list((Path.home() / ".vscode" / "extensions").glob("anthropic.claude-code-*/resources/native-binary/claude*"))
    candidates = [c for c in candidates if c.name in ("claude", "claude.exe")]
    return str(max(candidates, key=version)) if candidates else None


SKILL_DIR = REPO_ROOT / "skills" / "partner-incident-comms"
DEFAULT_MODEL = "claude-sonnet-5-5"


def skill_bundle() -> str:
    """SKILL.md (without front matter) followed by each template, as one instruction text."""
    text = (SKILL_DIR / "SKILL.md").read_text(encoding="utf-8")
    body = text.split("---", 2)[2] if text.startswith("---") else text
    parts = [body.strip(), "# Templates"]
    for t in sorted((SKILL_DIR / "templates").glob("*.md")):
        parts.append(f"## templates/{t.name}\n\n````markdown\n{t.read_text(encoding='utf-8').strip()}\n````")
    return "\n\n".join(parts) + "\n"


def run(ticket_id: str, claude: str, model: str) -> int:
    out_dir = OUTPUTS_DIR / ticket_id
    out_dir.mkdir(parents=True, exist_ok=True)
    # Clear the previous run's drafts (committed in git, so recoverable): a draft this run doesn't
    # write, such as a call brief after severity drops below High, must not survive into the score.
    for old in out_dir.glob("*.md"):
        old.unlink()
    transcript = out_dir / "transcript.jsonl"

    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(skill_bundle())
        system_file = f.name

    cmd = [
        claude, "-p", f"Work ticket {ticket_id} from the Partner Desk queue, following your instructions.",
        "--model", model,
        "--append-system-prompt-file", system_file,
        "--tools", "",                                   # no built-in tools at all
        "--mcp-config", str(REPO_ROOT / ".mcp.json"), "--strict-mcp-config",
        "--allowedTools", "mcp__partner-desk",           # auto-approve only the Partner Desk tools
        "--output-format", "stream-json", "--verbose",
        "--no-session-persistence",
    ]
    print(f"Running {ticket_id} with {model} ...", flush=True)
    with transcript.open("w", encoding="utf-8", newline="\n") as log:
        proc = subprocess.run(cmd, cwd=REPO_ROOT, stdout=log, stderr=subprocess.PIPE, text=True,
                              encoding="utf-8")
    Path(system_file).unlink(missing_ok=True)
    redact_file(transcript)  # no local user name or folder layout in committed transcripts

    tool_calls, result = [], None
    for line in transcript.read_text(encoding="utf-8").splitlines():
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        if msg.get("type") == "assistant":
            for block in msg.get("message", {}).get("content", []):
                if block.get("type") == "tool_use":
                    tool_calls.append(block["name"].removeprefix("mcp__partner-desk__"))
        if msg.get("type") == "result":
            result = msg

    print(f"Tool calls ({len(tool_calls)}): {', '.join(tool_calls)}")
    if result:
        print(f"Finished: {result.get('subtype')}, {result.get('num_turns')} turns, "
              f"{round(result.get('duration_ms', 0) / 1000)} s")
        print(result.get("result", "")[:1500])
    if proc.returncode:
        print(proc.stderr[-2000:], file=sys.stderr)
    print("Drafts:", ", ".join(sorted(p.name for p in out_dir.glob("*.md"))) or "none")
    return proc.returncode


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("ticket_id")
    p.add_argument("--claude", default=find_claude(), help="Path to the Claude Code CLI (default: on PATH, else the newest VS Code extension's)")
    p.add_argument("--model", default=DEFAULT_MODEL)
    args = p.parse_args()
    if not args.claude:
        p.error("Claude Code CLI not found: pass --claude <path>")
    return run(args.ticket_id.upper(), args.claude, args.model)


if __name__ == "__main__":
    sys.exit(main())
