"""Word counting shared by the save_draft tool and the eval, so the model and the scorer count the same way."""
from __future__ import annotations

import re

# Word limits from the author's Skill rules, per draft type.
WORD_LIMITS = {"partner_update_technician": 450, "partner_update_owner": 250}


def words(text: str) -> list[str]:
    """Lower-case words, keeping inner hyphens and apostrophes (e.g. remove-inboxrule, don't)."""
    return re.findall(r"[a-z0-9]+(?:['\-][a-z0-9]+)*", text.lower().replace("’", "'"))


def plain(md: str) -> str:
    """Markdown to plain prose for counting: drop code spans, link targets and markup."""
    md = re.sub(r"`[^`]*`", " x ", md)
    md = re.sub(r"\]\([^)]*\)", "]", md)
    return re.sub(r"[#*_>|\[\]]", " ", md)


def word_count(md: str) -> int:
    return len(words(plain(md)))
