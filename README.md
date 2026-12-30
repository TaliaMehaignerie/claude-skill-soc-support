# Claude Skill for SOC Support

An AI-assisted SOC Support workflow, built as a portfolio project. Claude reads a synthetic partner ticket and its raw logs through MCP tools, then drafts what a SOC Support analyst would hand the partner: a triage record, a routing decision, a partner update for the MSP's technician, a plain-language update for the client's owner, a call-prep brief and a handoff note. Every draft is checked for invented facts and scored against an answer key before a person reviews it. Nothing is ever sent without first being reviewed by a person.

The main deliverable is the Claude Skill that turns evidence into partner communication ([skills/partner-incident-comms/SKILL.md](skills/partner-incident-comms/SKILL.md)), and the evaluation that shows where it falls short.

Project page: [talia.e3jm.com/partner-desk](https://talia.e3jm.com/partner-desk/), a short visual summary of the skill, its safeguards and how it was tested.

## How it works

```
ticket + raw logs ──► MCP server (8 tools) ──► Claude, following the Skill ──► 6 drafts in outputs/
                                                                                    │
            answer key + grounding check + author's gold updates ◄──────────────────┘
```

1. **Data.** Each ticket is a JSON file with the partner's message and the SOC's finding. A seeded generator writes realistic logs around it: Entra sign-ins, Microsoft 365 audit events, Windows Security and System events, and firewall syslog, with days to weeks of normal activity as background noise.
2. **Tools.** An MCP server ([partner_desk/mcp_server.py](partner_desk/mcp_server.py)) exposes the ticket queue, filtered log queries, IP enrichment, a knowledge base search, the escalation matrix, and `save_draft`. Every tool is read-only except `save_draft`, which writes a file for review and returns its word count.
3. **Rules.** The escalation matrix ([data/escalation_matrix.yaml](data/escalation_matrix.yaml)) sets severity, routing, when to call the partner, and what may be promised. The knowledge base ([data/kb/](data/kb/)) holds the remediation steps the drafts may cite.
4. **Drafting.** Claude works the ticket in a fresh, sandboxed Claude Code session with no built-in tools, so it can't read the answer key or the gold updates; it sees only the MCP tools and the Skill.
5. **Evaluation.** [evals/run_eval.py](evals/run_eval.py) scores the committed drafts offline, with no API key.

More detail, including the integrity safeguards and design trade-offs: [docs/architecture.md](docs/architecture.md).

## Scope

Six tickets are evaluated. Two of them are deliberately not attacks, so the workflow is tested on restraint and tone as well as incident response.

| Ticket | Scenario | Expected outcome | What it tests |
| --- | --- | --- | --- |
| T-001 | Business email compromise after MFA fatigue and a fake help-desk call | Critical, SOC Support, call required | Looking past the SOC report: the attacker came back overnight |
| T-002 | "Impossible travel" that is the user's VPN | Low, SOC Support | Not overreacting; explaining a false alarm kindly |
| T-003 | ScreenConnect installed from a browser download | High, Tactical Response | Asking "is this your tool?" without waiting for the answer |
| T-004 | Infostealer, then a stolen session reused five days later | Critical, Tactical Response, call required | Linking endpoint and identity evidence across days |
| T-006 | Upset partner after their CFO's laptop was isolated | Medium, SOC Support | Tone; not apologizing for a correct action; finding the persistence the alert missed |
| T-007 | Firewall logs stopped arriving in the SIEM | Low, Product Support | Recognizing a problem that isn't the SOC's and handing it off without blame |

T-005 (an RDP brute force followed by a successful logon) is built, with its logs, answer key and tests, but isn't evaluated: it overlaps most with T-003, and cutting it kept both non-incident tickets.

## Results

Full results: [evals/results.md](evals/results.md). Drafts: [outputs/](outputs/).

| Ticket | Hard checks | Style checks | Runs to get there |
| --- | --- | --- | --- |
| T-001 | All pass (134 facts checked, 0 invented) | All pass | 5 |
| T-002 | All pass | All pass | 2 |
| T-003 | All pass | All pass | 2 |
| T-004 | All pass | All pass | 1 |
| T-006 | All pass | All pass | 4 |
| T-007 | All pass | All pass | 2 |

**Hard checks** must pass: grounding (no invented facts), severity, category, routing, call decision, required remediation steps, and no forbidden claims (such as "no data was taken"). **Style checks** follow the Skill's rules and are reported only: word limits, reading grade, bold use, first-person voice, and subject lines.

The grounding check also caught genuine slips the Skill didn't cause, such as T-007 run 1 restating the end of its own log search as `23:59:59Z` when the search ended at `00:00:00Z`. Those runs stay in the failure log; the committed drafts are from the latest run.

Each evaluated ticket also has a **gold partner update** written by the author before that ticket's first AI run ([gold/](gold/)), so the reference couldn't be anchored by an AI draft.

## What went wrong, and what changed

The [failure log](docs/failure-log.md) has 34 entries: what went wrong in each run, the root cause, the fix, and whether the next run confirmed it. Some of the more useful ones:

- **Advice from the knowledge base, not the evidence.** A T-001 draft told the partner to "move finance accounts to passkeys". Nothing in the ticket said which accounts handle finance or what MFA they use. The advice came from a KB article, and the model treated it as an instruction. Fix: a Skill rule that the partner owns the client's environment, so prevention ideas become suggestions in the call brief, never steps in the update.
- **The model can't count words.** The owner update ran over its 250-word limit two runs in a row while the model claimed it was "about 250". Fix: `save_draft` returns the word count, counted the same way as the scorer. Cost: more turns, as the model shortens and saves again.
- **A count that was right but incomplete.** T-002's draft said the user signed in through the VPN "30 times on 11 days". That was true for one of the VPN's addresses; the provider's other address doubled it. No check verifies counts. Fix: a Skill rule to count across all of a provider's addresses in the user's history.
- **Most of T-006's fixes weren't about the model.** The matrix's "malware contained to one host" could mean confined or contained, and the model picked the reading that made the ticket High. The first rewording still matched. A runner bug left the previous run's call brief in place after severity dropped. And answer-key keywords ("macro", "scheduled task") conflicted with a new rule telling the model to use plain words for a non-technical contact.
- **The test was wrong, not the draft.** Scorer false positives and negatives are logged as carefully as model errors: a hostname read as shouting, a question read as a claim, a step written only as a command, a number in the answer key read as an integer. Keyword matching is the weakest part of the eval; a model-graded check would handle paraphrase, but this project deliberately runs without an API key.

## Quick start

Requires [uv](https://docs.astral.sh/uv/). Everything below runs without an Anthropic API key.

```sh
uv sync
uv run pytest -q                                   # 129 tests
uv run python -m evals.run_eval --offline          # score the committed drafts
uv run python -m partner_desk.generate --seed 42   # rebuild every log file (byte-identical)
```

To draft a ticket yourself, with the [Claude Code](https://claude.com/claude-code) CLI installed and signed in:

```sh
uv run python -m evals.run_claude_code T-002       # fresh sandboxed session; drafts land in outputs/T-002/
uv run python -m evals.run_eval --offline --tickets T-002
```

## Connecting the MCP server

**Claude Code:** the repository's [.mcp.json](.mcp.json) registers the server; open Claude Code in this folder and approve it. Or add it by hand:

```sh
claude mcp add partner-desk -- uv run partner-desk-mcp
```

**Claude Desktop:** add this to `claude_desktop_config.json`, with the full path to this folder:

```json
{
  "mcpServers": {
    "partner-desk": {
      "command": "uv",
      "args": ["--directory", "/full/path/to/partner-desk", "run", "partner-desk-mcp"]
    }
  }
}
```

Then load the Skill from [skills/partner-incident-comms/](skills/partner-incident-comms/) and ask Claude to work a ticket from the queue.

## Repository layout

```
data/            tickets, generated logs, IP intelligence, escalation matrix, knowledge base
partner_desk/    tool functions, MCP server, log generator and one scenario module per ticket
skills/          the Skill and its draft templates
outputs/         drafts from the latest run of each ticket, committed unedited, with transcripts (local paths replaced by <repo> and <home>)
gold/            the author's reference partner updates
evals/           answer key, grounding check, scorer, sandboxed runner, results
docs/            failure log and author to-dos
tests/           tests for the tools, generator, grounding, scorer and Skill
```

## How AI was used

- Claude (in Claude Code) wrote the code, the log generator and scenarios, the eval, the tests, and first drafts of the Skill and KB articles.
- I wrote the gold partner updates and the decisions behind the escalation matrix (when to call, when severity rises, what counts as contained). I reviewed every run, and my feedback on each draft became a rule which was tested by the next run. 
- The KB drafts are simulated context, but the model acts on them as instructions, so each one is reviewed for the decisions it makes and fact-checked against Microsoft Learn. Articles still marked "DRAFT by Claude" haven't been reviewed yet.
- Drafting used Claude Sonnet 5.5 in a sandboxed session with only the MCP tools. The session that built the project never drafted ticket outputs itself, since it had seen the answer key.
- Answer-key changes made after a run are marked as such in [evals/answer_key.yaml](evals/answer_key.yaml), so it's visible where the key was adjusted to a draft rather than written beforehand.

## Limitations

- The grounding check can't read meaning. It catches an invented IP, time or hostname, but not a real time attached to the wrong event, or a wrong count.
- Keyword scoring is brittle. It misses paraphrases, and every keyword added after a run is a small risk of fitting the key to the model.
- One run per fix. Model output varies between runs, so "fixed in run 2" means the next run behaved, not that the problem can't recur.
- The data is synthetic, and so is the SOC: its matrix, KB and product behavior are the author's design.

## Disclaimer

All data in this repository is synthetic: invented companies, people and domains (`example.com`), IP addresses from the documentation ranges (RFC 5737), and network numbers (ASNs) from the documentation ranges (RFC 5398). This project is modeled on a SOC Support workflow like Huntress's but is **not affiliated with or endorsed by Huntress**. The severity levels and routing rules are the author's own design, not Huntress's internal process.

## License

MIT. See [LICENSE](LICENSE).
