# Partner Desk (working name)

> **Status: work in progress.** This README is a stub and will be finished on Day 3.

Partner Desk is an AI-assisted SOC Support workflow. Claude reads a synthetic partner ticket and its raw logs through MCP tools, then drafts what an analyst would hand a partner: a triage record, a routing decision, partner updates for two audiences, a call-prep brief and a handoff note. Every draft is scored for invented facts before a person reviews it. Nothing is ever sent.

## Scope

Six tickets are evaluated: T-001 to T-004, T-006 and T-007. T-005 (an RDP brute force followed by a successful logon) is built, with its logs, answer key and tests, but is not evaluated: it overlaps most with T-003, and cutting it kept both non-incident tickets.

## Quick start

```sh
uv sync
uv run evals/run_eval.py --offline   # scores committed drafts, no API key needed
```

## Results

_Coming soon._

## Failure log highlights

_Coming soon._ See [docs/failure-log.md](docs/failure-log.md).

## Connecting the MCP server

_Coming soon:_ Claude Desktop config snippet and the `claude mcp add` command for Claude Code.

## How AI was used

_Coming soon:_ what Claude built, what the author wrote, and how the output was checked.

## Disclaimer

All data in this repository is synthetic: invented companies, people and domains (`example.com`), and IP addresses from the documentation ranges (RFC 5737), and network numbers (ASNs) from the documentation ranges (RFC 5398). This project is modeled on a SOC Support workflow like Huntress's but is **not affiliated with or endorsed by Huntress**. The severity levels and routing rules are the author's own design, not Huntress's internal process.

## License

MIT. See [LICENSE](LICENSE).
