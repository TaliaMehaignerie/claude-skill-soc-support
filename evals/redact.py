"""Remove local paths from run transcripts before they are committed.

Claude Code's stream-json output records the working directory, the session folder and temporary
paths, all of which carry the local user name and folder layout. This replaces the repository path
with <repo>, Claude Code's project id for it with <repo-id>, and the home folder with <home>.
Nothing else in a transcript changes.

    uv run python -m evals.redact outputs/*/transcript.jsonl
"""

from __future__ import annotations

import os
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]


def _spellings(path: str | os.PathLike[str]) -> list[str]:
    """The ways a Windows or POSIX path appears in a JSON transcript, longest first."""
    raw = str(path)
    forms = {raw, raw.replace("\\", "/"), raw.replace("\\", "\\\\")}
    return sorted(forms, key=len, reverse=True)


def redact(text: str, root: str | os.PathLike[str] = REPO_ROOT, home: str | os.PathLike[str] | None = None) -> str:
    """Paths may be Windows or POSIX paths (PureWindowsPath on any OS), so only their text is used."""
    home = home or Path.home()
    # Claude Code names a project's session folder after its path, every non-alphanumeric as "-".
    project_id = re.sub(r"[^A-Za-z0-9]", "-", str(root))
    for form in _spellings(root):
        text = re.sub(re.escape(form), "<repo>", text, flags=re.IGNORECASE)
    text = re.sub(re.escape(project_id), "<repo-id>", text, flags=re.IGNORECASE)
    for form in _spellings(home):
        text = re.sub(re.escape(form), "<home>", text, flags=re.IGNORECASE)
    return text


def redact_file(path: Path, root: str | os.PathLike[str] = REPO_ROOT, home: str | os.PathLike[str] | None = None) -> bool:
    """Redact a file in place. Returns whether it changed."""
    before = path.read_text(encoding="utf-8")
    after = redact(before, root, home)
    if after != before:
        path.write_text(after, encoding="utf-8", newline="\n")
    return after != before


def main(argv: list[str]) -> int:
    for name in argv:
        if redact_file(Path(name)):
            print(f"redacted {name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
