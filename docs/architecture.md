# Architecture

How Partner Desk is put together, and why. For what the project is and how to run it, see the [README](../README.md).

## Overview

```
                      ┌──────────────────────────── data/ ─────────────────────────────┐
partner_desk/         │ tickets/*.json   logs/<ticket>/*.jsonl   ip_intel.json          │
  scenarios/ + synth ─┼─► (generated, seeded)                                           │
  generate.py         │ escalation_matrix.yaml   kb/*.md                                │
                      └───────────────────────────────┬────────────────────────────────┘
                                                      │ read
                                    partner_desk/tools.py  (all tool logic)
                                         │                       │
                         partner_desk/mcp_server.py     evals/ (tests and scoring call
                         (thin MCP wrapper, stdio)       the same functions)
                                         │
              Claude + skills/partner-incident-comms (Claude Code, Claude Desktop, or the sandboxed runner)
                                         │ save_draft
                                   outputs/<ticket>/*.md + transcript.jsonl
                                         │
     evals/grounding.py + evals/run_eval.py + evals/answer_key.yaml  ──►  evals/results.md / .json
```

Three rules shape the design:

1. **One implementation of every tool.** `partner_desk/tools.py` holds all tool logic. The MCP server wraps it; the eval and tests call it directly. What the model sees and what is tested can't drift apart.
2. **The model can't see the answers.** No tool reads `evals/`, the answer key lives outside `data/`, and the sandboxed runner gives the model no file access at all.
3. **Nothing is sent.** The only tool that writes is `save_draft`, and it writes a local Markdown file.

## Data

**Tickets** (`data/tickets/T-00N.json`) are hand-written: the partner's message, the SOC's finding with indicators, the client's timezone, the log sources available, and sometimes related findings or partner details (such as the partner's own remote-management tool, as a SOC would know it from onboarding).

**Logs** are generated. Each ticket has a scenario module (`partner_desk/scenarios/t00N.py`) whose docstring tells the story and whose `generate(rng)` returns events per log source. Shared builders in `partner_desk/synth.py` produce records shaped like the real thing: Entra sign-ins, Microsoft 365 unified audit events, Windows Security and System events, firewall syslog. Each scenario mixes days to weeks of ordinary activity (`noise_day`) around the attack, so the evidence has to be found rather than read off.

`partner_desk/generate.py` rebuilds every log file and `data/ip_intel.json` from a seed:

- **Deterministic.** Each ticket gets its own `random.Random(f"{seed}:{ticket_id}")`, so changing one scenario doesn't change another's output. The same seed gives byte-identical files (`.gitattributes` forces LF line endings), and a test fails if the committed logs are stale.
- **Safe by construction.** Before writing, the generator rejects any IP outside the documentation ranges (RFC 5737), any network number outside the documentation ASNs (RFC 5398), and any domain outside the reserved `example.com/.net/.org` names. A scenario can't leak a real address by accident.

**The escalation matrix** (`data/escalation_matrix.yaml`) is loaded through strict pydantic models (`partner_desk/matrix.py`): unknown fields are errors, severity levels must be in order, and every category must route to a defined team. The model receives the parsed matrix (`model_dump()`), so YAML comments are notes for people only.

**The knowledge base** (`data/kb/*.md`) holds the remediation steps drafts may cite. Articles are written in general terms, with no ticket's names, addresses or accounts, so they guide without giving answers away.

## Tools

| Tool | Purpose |
| --- | --- |
| `list_queue` | Tickets in the queue, optionally by status |
| `get_ticket` | One ticket, in full |
| `query_logs` | Events from one log source, filtered by user, host, IP, time window, event IDs or operations (default 200, max 500 per call; says when results are truncated) |
| `enrich_ip` | Location, network, owner and tags for an address |
| `search_kb` | Top KB articles for a query, with the best-matching excerpt |
| `get_kb_article` | One article's full text |
| `get_escalation_matrix` | Severity rubric, routing rules, call rules, partner commitments |
| `save_draft` | Writes `outputs/<ticket>/<draft_type>.md`; returns the word count and, for partner updates, the limit and how far over it is |

Design choices:

- **Errors the model can act on.** Tools raise `ToolError` with a fix in the message ("Use the form T-001"). The MCP wrapper converts it to the SDK's `ToolError`, so the model sees the message; any other exception stays hidden as a crash.
- **Filtering, not paging.** `query_logs` matches users and IPs across every field where they appear (sign-in IPs, audit client IPs, Windows source and destination addresses, syslog fields), so one filter finds an entity everywhere.
- **Feedback instead of instructions.** The model couldn't count words reliably, so `save_draft` counts them, using the same function as the scorer (`partner_desk/text.py`).
- **Annotations.** Every tool is marked read-only except `save_draft`, which is marked non-destructive and closed-world.

## The Skill

`skills/partner-incident-comms/SKILL.md` is the workflow and the rules; `templates/` holds one template per draft. The Skill tells the model to:

1. Read the ticket (treating its `created_at` as "now") and every question the partner asks.
2. Read the matrix: severity, routing, calls and promises come from it, not general knowledge.
3. Investigate past the SOC's report, across every log source.
4. Find remediation steps in the KB, or mark them "not in the KB".
5. Save six drafts in a fixed order, then run a checklist.

Most rules came from reviewing runs: evidence rules (copy identifiers exactly, attribute what only the partner reported, "absence is not proof", count a provider across all its addresses, no invented reasons for SOC actions), audience rules (pitch the update to the contact's role, lead with the impact when the partner is upset), and style rules (word limits, bold, voice, subject lines). [docs/failure-log.md](failure-log.md) records where each one came from.

## Running a ticket

`evals/run_claude_code.py` runs one ticket in a fresh Claude Code session:

- **Sandboxed.** `--tools ""` removes every built-in tool (no file reading, shell or web); `--strict-mcp-config` loads only this repo's MCP server; `--allowedTools mcp__partner-desk` auto-approves only its tools; `--no-session-persistence` keeps no memory between runs.
- **Instructions.** The Skill and its templates are bundled into one file passed with `--append-system-prompt-file`.
- **Clean slate.** The previous run's drafts are deleted first (they're in git), so a draft this run doesn't write can't survive into the score.
- **Record.** The full stream-JSON transcript is saved beside the drafts.

This uses the Claude Code CLI and the signed-in account rather than an API key. The trade-off: no API key also means no model-graded scoring.

## Evaluation

### Grounding (`evals/grounding.py`)

A mechanical check, with no AI involved, that every checkable fact in a ticket's drafts exists in that ticket's data. It extracts IPs, emails, domains, hostnames, ASNs, event IDs, error codes, inbox rule names, ISO timestamps and clock times, and looks each one up:

- **Exact matches** for addresses and domains, not substrings.
- **Timestamps** must match an event to the second if seconds are given, or to the minute if not.
- **Clock times** ("7:03 a.m. Central") carry no date, so to stay strict they must match a time from an event involving something the drafts mention, respect a.m./p.m. and UTC versus local, and name the client's own zone.
- **Allowed without a log event:** the run's own `query_logs` time bounds (read from the transcript), the matrix's next-check deadlines, times of day the SOC finding states ("isolated at 19:49 UTC"), any time after the ticket was created (a commitment, since no log event can postdate the ticket), times after scheduling words ("next update by 11:00"), and event IDs named in the KB.

It can't read meaning: a real time attached to the wrong event, or a wrong count, passes.

### Scoring (`evals/run_eval.py`)

Scores each ticket's committed drafts against `evals/answer_key.yaml`.

- **Hard checks** (must pass): grounding, severity, category, route (owner matches; never a forbidden team), call (a call brief exists exactly when severity is Critical or High; "required" when the key expects it), required steps in the technician update, and no forbidden claims in the partner updates or call brief.
- **Style checks** (reported only): owner update length and reading grade, technician update length, bold, first-person voice, subject lines.
- **Keyword matching** finds a keyword's words in order within a short window, ignores filler words, and keeps text inside code spans (a step given only as a command counts). Forbidden claims skip negations, hypotheticals and questions. Recommended steps marked `in: suggestions` are scored in the call brief and handoff, where the Skill puts prevention ideas.
- **Answer-key conventions.** Keywords added after a run carry a comment saying which run, so adjustments to fit a draft stay visible. `evaluated: false` keeps a built ticket out of scope.
- **Output.** `evals/results.md` and `results.json`. The exit code is 1 if a hard check fails; `--exit-zero` reports without failing, for CI.

## Integrity safeguards

| Risk | Safeguard |
| --- | --- |
| The model reads the answers | No tool reads `evals/`; the runner gives the model no file access |
| The Skill leaks a scenario's answers | A test fails if any ticket's IPs, addresses, hostnames, names or key times appear in the Skill or templates |
| The KB gives answers away | Articles are written without ticket specifics, and checked for them |
| The reference is anchored by AI output | The author wrote each gold update before that ticket's first run |
| The building session contaminates drafts | The session that built the project (and saw the answer key) never drafted ticket outputs |
| The key is quietly fitted to the model | Post-run keyword additions are marked with the run that prompted them |
| Drafts are tidied before scoring | Drafts and transcripts are committed unedited after each run |

## Tests and CI

`tests/` covers the tools, the matrix schema, the generator (determinism, freshness of committed logs, and one story test per ticket checking that the logs actually support the story), grounding (each kind of invented fact is caught; each allowance is tested), the scorer, and the Skill's leak test.

CI (`.github/workflows/ci.yml`) installs with `uv sync --locked`, runs the tests, scores the committed drafts offline, and fails if the committed results differ from a fresh score. It checks that results are reproducible rather than that every check passes, because one failure is left in place on purpose.

## Trade-offs

- **No API key.** Drafts come from the Claude Code CLI, so there's no batch runner, no model-graded checks, and one run per fix. Keyword scoring is the visible cost.
- **Mechanical grounding.** Fast, transparent and free, but blind to meaning. Human review covers the rest, and the failure log shows what it caught.
- **Synthetic everything.** Data, SOC, matrix and KB are invented, which makes the project safe to publish and fully reproducible, at the cost of realism the author has to supply through review.

## Adding a ticket

1. Write `data/tickets/T-00N.json`.
2. Add `partner_desk/scenarios/t00N.py` (story docstring, `TICKET_ID`, `generate(rng)`) and register it in `partner_desk/scenarios/__init__.py`.
3. Run `uv run python -m partner_desk.generate --seed 42` and add a story test to `tests/test_generate.py`.
4. Add the ticket's entry to `evals/answer_key.yaml`, and any KB article it needs.
5. Write the gold partner update in `gold/` before the first run.
6. Run it with `uv run python -m evals.run_claude_code T-00N`, then score it.
