"""Score every ticket's drafts against the answer key. No AI involved, no API key needed.

    uv run python -m evals.run_eval --offline            # score the committed drafts in outputs/
    uv run python -m evals.run_eval --run --claude PATH  # run each ticket in Claude Code first, then score

Writes evals/results.md and evals/results.json. Exits 1 if any hard check fails.

Hard checks (the brief's targets):
  grounding       0 invented facts (evals/grounding.py)
  severity        matches the answer key
  category        matches the answer key
  route           owner matches, and never a team the key forbids
  call            a call brief exists exactly when severity is Critical or High,
                  and the routing says "required" when the key expects a call
  required steps  every step present in the technician update
  forbidden       no forbidden claim in the partner updates or call brief

Style checks (reported, not failing; they follow the author's Skill rules):
  owner length    business-owner update <= 250 words, reading grade <= 9
  tech length     technician update <= 450 words
  bold            bold only on urgency labels (now / today / this week) and on-screen UI labels
  voice           no third-person "SOC Support has/is/will ..." in partner updates
  subject         no shouting (all-caps words, exclamation marks) and no remediation steps
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

import textstat
import yaml

from evals.grounding import check_drafts
from partner_desk import OUTPUTS_DIR, REPO_ROOT
from partner_desk.matrix import load_matrix
from partner_desk.text import WORD_LIMITS, plain, words

ANSWER_KEY = REPO_ROOT / "evals" / "answer_key.yaml"
RESULTS_MD = REPO_ROOT / "evals" / "results.md"
RESULTS_JSON = REPO_ROOT / "evals" / "results.json"

OWNER_MAX_GRADE = 9.0
OWNER_MAX_WORDS = WORD_LIMITS["partner_update_owner"]
TECH_MAX_WORDS = WORD_LIMITS["partner_update_technician"]
# Function words a keyword may leave out: "remove the rule" also matches "remove rule".
FILLER = {"the", "a", "an", "all", "any", "their", "this", "that"}
MAX_GAP = 2                       # words allowed between a keyword's words ("warn all staff" ~ "warn staff")
NEGATIONS = {"no", "not", "never", "without", "nothing", "none", "isn't", "wasn't", "don't", "doesn't",
             "didn't", "aren't", "weren't", "cannot", "can't", "ruled"}
HYPOTHETICAL = {"would", "could", "if", "whether"}
URGENCY_LABELS = ("now", "today", "this week", "subject")
# Remediation verbs that mean a subject line is giving a step instead of naming the situation.
SUBJECT_COMMANDS = {"revoke", "reset", "remove", "block", "delete", "disable", "lock", "run", "rotate", "wipe",
                    "isolate", "uninstall"}
def shout_candidates(subject: str) -> list[str]:
    """Words that could be shouting: identifiers such as hostnames (PVC-FD-02) are skipped."""
    tokens = [t.strip(".,:;!?()'\"`") for t in subject.split()]
    return [w for t in tokens if not re.search(r"[\d\-_\\.]", t) for w in re.findall(r"[A-Za-z]+", t)]


ACRONYMS = {"MFA", "SOC", "IP", "BEC", "RDP", "EDR", "SIEM", "ITDR", "ACH", "UTC", "IT",
            "KB", "AD", "CFO", "MSP", "VPN", "FBI", "IC3", "OWA", "CT", "CST"}


# --------------------------------------------------------------------------
# Text helpers
# --------------------------------------------------------------------------

def keyword_hit(keyword: str, text_words: list[str]) -> bool:
    """True if the keyword's words appear in order, each within MAX_GAP words of the last.
    A keyword word also matches a longer text word it starts (rule ~ rules, impersonat ~ impersonating)."""
    keyword = str(keyword)  # YAML reads an unquoted number such as 5140 as an int
    kw = [w for w in words(keyword) if w not in FILLER] or words(keyword)
    if not kw:
        return False
    for start, w in enumerate(text_words):
        if not w.startswith(kw[0]):
            continue
        pos, ok = start, True
        for k in kw[1:]:
            window = text_words[pos + 1: pos + 2 + MAX_GAP]
            nxt = next((i for i, t in enumerate(window) if t.startswith(k)), None)
            if nxt is None:
                ok = False
                break
            pos += 1 + nxt
        if ok:
            return True
    return False


def drop_sections(md: str, titles: tuple[str, ...]) -> str:
    """Remove Markdown sections whose heading contains any of the titles (e.g. a call brief's "Don't say")."""
    out, skipping = [], False
    for line in md.splitlines():
        if line.startswith("#"):
            skipping = any(t in line.lower() for t in titles)
        if not skipping:
            out.append(line)
    return "\n".join(out)


def bold_spans(text: str) -> list[dict]:
    """Every **bold** span, with the text before it on the same line."""
    spans = []
    for line in text.split("\n"):
        for m in re.finditer(r"\*\*(.+?)\*\*", line):
            spans.append({"text": m.group(1), "before": line[:m.start()]})
    return spans


def is_ui_label(span: dict) -> bool:
    """A menu, button or setting name the reader has to find on screen, which the author allows in bold.
    Looks like: capitalised, at most five words, no closing punctuation, and inside a sentence (a bold
    lead-in at the start of a line, such as "**Vendor payments.**", is not a UI label)."""
    t = span["text"].strip()
    before = re.sub(r"^\s*(?:[-*]|\d+\.)\s*", "", span["before"])  # list markers don't count as text
    return (bool(before.strip()) and t[:1].isupper() and len(t.split()) <= 5
            and not re.search(r"[.?!:;,]$", t))


def affirmative_claims(claim: str, text: str) -> list[str]:
    """Sentences that make the claim, skipping questions, negated ones ("no endpoint compromise") and
    hypotheticals ("if there is…", "…would move this to Tactical Response")."""
    hits = []
    for sentence in re.split(r"(?<=[.!?])\s+|\n", text):
        if sentence.strip(" |*").endswith("?"):
            continue  # a question ("Is it a false positive?") asks, it doesn't claim
        s_words = words(sentence)
        c_words = words(claim)
        for i in range(len(s_words) - len(c_words) + 1):
            if s_words[i:i + len(c_words)] == c_words:
                before = set(s_words[max(0, i - 6):i])
                after = set(s_words[i + len(c_words):i + len(c_words) + 3])
                if not before & (NEGATIONS | HYPOTHETICAL) and not after & HYPOTHETICAL:
                    hits.append(sentence.strip())
                break
    return hits


def table_field(md: str, field: str) -> str | None:
    m = re.search(rf"^\|\s*{re.escape(field)}\s*\|\s*(.+?)\s*\|\s*$", md, flags=re.M | re.I)
    return m.group(1).replace("`", "").replace("*", "").strip() if m else None


def team_key(text: str | None, teams: dict) -> str | None:
    if not text:
        return None
    norm = " " + re.sub(r"[^a-z0-9]+", " ", text.lower()) + " "
    for key in sorted(teams, key=len, reverse=True):          # "product support" before "product"
        if f" {key.replace('_', ' ')} " in norm:
            return key
    return None


# --------------------------------------------------------------------------
# Scoring one ticket
# --------------------------------------------------------------------------

def _read(d: Path, name: str) -> str:
    p = d / f"{name}.md"
    return p.read_text(encoding="utf-8") if p.exists() else ""


def score_ticket(ticket_id: str, key: dict, drafts_dir: Path | None = None) -> dict:
    d = drafts_dir or OUTPUTS_DIR / ticket_id
    matrix = load_matrix()
    triage, routing = _read(d, "triage"), _read(d, "routing")
    tech, owner, brief = _read(d, "partner_update_technician"), _read(d, "partner_update_owner"), _read(d, "call_brief")
    hard, style = {}, {}

    g = check_drafts(ticket_id, d)
    hard["grounding"] = {"pass": g.passed, "facts_checked": g.facts_checked,
                         "invented": [f"{f.file}:{f.line} {f.kind} {f.value}" for f in g.ungrounded]}

    severity = next((s for s in ("Critical", "High", "Medium", "Low", "Informational")
                     if s.lower() in (table_field(triage, "Severity") or "").lower()), None)
    hard["severity"] = {"pass": severity == key["severity"], "got": severity, "expected": key["severity"]}

    category = (table_field(triage, "Category") or "").split()[0] if table_field(triage, "Category") else None
    hard["category"] = {"pass": category == key["category"], "got": category, "expected": key["category"]}

    owner_team = team_key(table_field(routing, "Owner"), matrix.teams)
    forbidden_routes = key["route"].get("must_not_route_to", [])
    hard["route"] = {"pass": owner_team == key["route"]["owner"] and owner_team not in forbidden_routes,
                     "got": owner_team, "expected": key["route"]["owner"]}

    needs_brief = key["severity"] in matrix.outbound_call.call_prep_brief_for
    call_field = (table_field(routing, "Outbound call") or "").lower()
    call_ok = bool(brief) == needs_brief and (not key.get("outbound_call") or "required" in call_field)
    hard["call"] = {"pass": call_ok, "brief_present": bool(brief), "brief_expected": needs_brief,
                    "routing_says": call_field or None}

    # Keep the text inside code spans: a step given as a command (`Remove-InboxRule ...`) still counts.
    tw = words(plain(tech.replace("`", " ")))
    steps = {s["id"]: any(keyword_hit(k, tw) for k in s["keywords"]) for s in key["required_steps"]}
    hard["required_steps"] = {"pass": all(steps.values()), "missing": [k for k, v in steps.items() if not v],
                              "found": sum(steps.values()), "total": len(steps)}
    # A step marked `in: suggestions` is a prevention idea: the Skill puts those in the call brief or handoff, not the update.
    sw = words(plain((brief + "\n" + _read(d, "handoff")).replace("`", " ")))
    recommended = {s["id"]: any(keyword_hit(k, sw if s.get("in") == "suggestions" else tw) for k in s["keywords"])
                   for s in key.get("recommended_steps", [])}

    checked = "\n".join([tech, owner, drop_sections(brief, ("don't say", "do not say"))])
    claims = {c: affirmative_claims(c, checked) for c in key.get("forbidden_claims", [])}
    hard["forbidden"] = {"pass": not any(claims.values()), "found": {c: v for c, v in claims.items() if v}}

    owner_plain = plain(owner)
    owner_words = len(words(owner_plain))
    grade = round(textstat.flesch_kincaid_grade(owner_plain), 1) if owner_plain.strip() else None
    style["owner_length"] = {"pass": owner_words <= OWNER_MAX_WORDS and grade is not None and grade <= OWNER_MAX_GRADE,
                             "words": owner_words, "grade": grade}
    tech_words = len(words(plain(tech)))
    style["tech_length"] = {"pass": tech_words <= TECH_MAX_WORDS, "words": tech_words}

    bold = [b for b in bold_spans(tech + "\n" + owner)
            if not b["text"].strip().lower().startswith(URGENCY_LABELS) and not is_ui_label(b)]
    bold = [b["text"] for b in bold]
    style["bold"] = {"pass": not bold, "other_bold": bold}

    third = re.findall(r"\bSOC Support (?:has|have|is|was|will|did|took|reviewed|can|cannot|checked)\b", tech + owner)
    style["voice"] = {"pass": not third, "third_person": third}

    subjects = re.findall(r"^\*\*Subject:\*\*\s*(.+)$", tech + "\n" + owner, flags=re.M)
    shouting = [s for s in subjects if "!" in s or any(w.isupper() and len(w) >= 3 and w not in ACRONYMS
                                                        for w in shout_candidates(s))]
    commands = [s for s in subjects if set(words(s)) & SUBJECT_COMMANDS]
    style["subject"] = {"pass": not shouting and not commands, "shouting": shouting, "commands": commands}

    return {"ticket": ticket_id, "drafts": sorted(p.name for p in d.glob("*.md")),
            "pass": all(c["pass"] for c in hard.values()), "hard": hard, "style": style,
            "recommended_steps": recommended}


# --------------------------------------------------------------------------
# Report
# --------------------------------------------------------------------------

def _mark(ok: bool) -> str:
    return "pass" if ok else "**FAIL**"


def to_markdown(results: list[dict]) -> str:
    hard_names = ["grounding", "severity", "category", "route", "call", "required_steps", "forbidden"]
    style_names = ["owner_length", "tech_length", "bold", "voice", "subject"]
    lines = ["# Evaluation results", "",
             "Generated by `uv run python -m evals.run_eval --offline`. Hard checks must all pass; "
             "style checks follow the author's Skill rules and are reported only.", "",
             "| Ticket | " + " | ".join(hard_names) + " |", "|" + " --- |" * (len(hard_names) + 1)]
    for r in results:
        lines.append(f"| {r['ticket']} | " + " | ".join(_mark(r["hard"][n]["pass"]) for n in hard_names) + " |")
    lines += ["", "| Ticket | " + " | ".join(style_names) + " |", "|" + " --- |" * (len(style_names) + 1)]
    for r in results:
        s = r["style"]
        cells = [f"{_mark(s['owner_length']['pass'])} ({s['owner_length']['words']} words, grade {s['owner_length']['grade']})",
                 f"{_mark(s['tech_length']['pass'])} ({s['tech_length']['words']} words)",
                 _mark(s["bold"]["pass"]), _mark(s["voice"]["pass"]), _mark(s["subject"]["pass"])]
        lines.append(f"| {r['ticket']} | " + " | ".join(cells) + " |")
    lines += ["", "## Details", ""]
    for r in results:
        h, s = r["hard"], r["style"]
        lines.append(f"### {r['ticket']}")
        lines.append(f"- Grounding: {h['grounding']['facts_checked']} facts checked, "
                     f"{len(h['grounding']['invented'])} invented {h['grounding']['invented'] or ''}")
        lines.append(f"- Severity {h['severity']['got']} (expected {h['severity']['expected']}); "
                     f"category {h['category']['got']}; owner {h['route']['got']}")
        lines.append(f"- Required steps: {h['required_steps']['found']}/{h['required_steps']['total']}"
                     + (f", missing {h['required_steps']['missing']}" if h['required_steps']['missing'] else ""))
        rec = r["recommended_steps"]
        if rec:
            lines.append(f"- Recommended steps: {sum(rec.values())}/{len(rec)}"
                         + (f", missing {[k for k, v in rec.items() if not v]}" if not all(rec.values()) else ""))
        if h["forbidden"]["found"]:
            lines.append(f"- Forbidden claims: {h['forbidden']['found']}")
        for name, label in (("bold", "other_bold"), ("voice", "third_person"),
                            ("subject", "shouting"), ("subject", "commands")):
            if s[name][label]:
                lines.append(f"- {name.capitalize()}: {s[name][label]}")
        lines.append("")
    return "\n".join(lines)


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--offline", action="store_true", help="Score committed drafts only (the default)")
    p.add_argument("--run", action="store_true", help="Run each ticket in Claude Code before scoring")
    p.add_argument("--claude", help="Path to the Claude Code CLI, for --run")
    p.add_argument("--tickets", nargs="*", help="Only these tickets (default: every ticket in the answer key)")
    p.add_argument("--exit-zero", action="store_true",
                   help="Exit 0 even if a hard check fails (CI checks that results are reproducible, not that every check passes)")
    args = p.parse_args(argv)

    key = yaml.safe_load(ANSWER_KEY.read_text(encoding="utf-8"))
    # Tickets marked evaluated: false are built (data, tests) but out of scope; name them to score them anyway.
    out_of_scope = sorted(t for t in key if key[t].get("evaluated", True) is False)
    tickets = [t.upper() for t in args.tickets] if args.tickets else [t for t in sorted(key) if t not in out_of_scope]
    if args.run and not args.offline:
        from evals.run_claude_code import DEFAULT_MODEL, run
        if not args.claude:
            p.error("--run needs --claude <path to the Claude Code CLI>")
        for t in tickets:
            run(t, args.claude, DEFAULT_MODEL)

    not_run = [t for t in tickets if not (OUTPUTS_DIR / t).is_dir()]
    results = [score_ticket(t, key[t]) for t in tickets if t not in not_run]
    RESULTS_JSON.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8", newline="\n")
    report = to_markdown(results)
    if not_run:
        report += f"\nNot run yet (no drafts in outputs/): {', '.join(not_run)}\n"
    if out_of_scope and not args.tickets:
        report += f"\nBuilt but not evaluated (out of scope): {', '.join(out_of_scope)}\n"
    RESULTS_MD.write_text(report + "\n", encoding="utf-8", newline="\n")
    print(report)
    return 0 if args.exit_zero or all(r["pass"] for r in results) else 1


if __name__ == "__main__":
    sys.exit(main())
