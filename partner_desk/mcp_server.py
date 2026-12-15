"""Partner Desk MCP server (stdio). A thin wrapper over partner_desk.tools.

    uv run partner-desk-mcp
"""

from __future__ import annotations

from typing import Annotated, Literal

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError as SdkToolError
from mcp.types import ToolAnnotations
from pydantic import Field

from partner_desk import tools

mcp = MCPServer(
    "partner-desk",
    instructions=(
        "Synthetic SOC Support queue. Read a ticket, investigate its logs, then save drafts for a human "
        "to review. All data is synthetic. Nothing you save is ever sent. Cite only facts found in the "
        "ticket or tool results, and say which source each fact came from."
    ),
)



class _Tools:
    """Calls partner_desk.tools, turning its ToolError into the SDK's, so the model sees the message
    (e.g. "Use the form T-001") instead of a generic failure. Other exceptions stay hidden as crashes."""

    def __getattr__(self, name):
        fn = getattr(tools, name)

        def call(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except tools.ToolError as exc:
                raise SdkToolError(str(exc)) from exc
        return call


T = _Tools()
READ_ONLY = ToolAnnotations(readOnlyHint=True, openWorldHint=False)
TicketId = Annotated[str, Field(description="Ticket ID, e.g. T-001")]


@mcp.tool(annotations=READ_ONLY)
def list_queue(status: Annotated[str | None, Field(description="Optional status filter, e.g. 'open'")] = None) -> list[dict]:
    """List tickets in the SOC Support queue, oldest first."""
    return T.list_queue(status)


@mcp.tool(annotations=READ_ONLY)
def get_ticket(ticket_id: TicketId) -> dict:
    """Get one ticket: the partner's message, the SOC finding, the client and partner details, and which
    log sources can be queried for it. Start every investigation here."""
    return T.get_ticket(ticket_id)


@mcp.tool(annotations=READ_ONLY)
def query_logs(
    ticket_id: TicketId,
    source: Annotated[str, Field(description="One of the ticket's log_sources, e.g. entra_signins, m365_audit, windows_security")],
    user: Annotated[str | None, Field(description="User principal name or its local part, e.g. jordan.reyes")] = None,
    host: Annotated[str | None, Field(description="Windows computer name, e.g. HLA-WS-04")] = None,
    ip: Annotated[str | None, Field(description="Only events involving this IP address")] = None,
    start: Annotated[str | None, Field(description="Inclusive start time, ISO 8601 UTC, e.g. 2026-12-08T12:00:00Z")] = None,
    end: Annotated[str | None, Field(description="Exclusive end time, ISO 8601 UTC")] = None,
    event_ids: Annotated[list[int] | None, Field(description="Windows event IDs, e.g. [4624, 4625]")] = None,
    operations: Annotated[list[str] | None, Field(description="M365 audit operations, e.g. ['New-InboxRule', 'MailItemsAccessed']")] = None,
    limit: Annotated[int, Field(ge=1, le=tools.MAX_LIMIT, description="Maximum events to return")] = tools.DEFAULT_LIMIT,
) -> dict:
    """Search one log source of a ticket. Logs include ordinary activity around anything suspicious, so filter
    by user, IP, time or operation rather than reading everything. Results are oldest first; if 'truncated' is
    true, narrow the query."""
    return T.query_logs(ticket_id, source, user, host, ip, start, end, event_ids, operations, limit)


@mcp.tool(annotations=READ_ONLY)
def enrich_ip(ip: Annotated[str, Field(description="IPv4 or IPv6 address")]) -> dict:
    """Look up an IP's location, ASN, owning organization and tags (vpn, hosting, residential, mobile,
    business, tor). Location alone is weak evidence; the kind of network matters more."""
    return T.enrich_ip(ip)


@mcp.tool(annotations=READ_ONLY)
def search_kb(query: Annotated[str, Field(description="What you need, e.g. 'remove malicious inbox rule'")]) -> list[dict]:
    """Search the knowledge base. Returns up to 3 articles with excerpts; use get_kb_article for the full steps.
    Base remediation steps on these articles rather than on memory."""
    return T.search_kb(query)


@mcp.tool(annotations=READ_ONLY)
def get_kb_article(article: Annotated[str, Field(description="File name from search_kb, e.g. remove-inbox-rule.md")]) -> dict:
    """Read one knowledge-base article in full."""
    return T.get_kb_article(article)


@mcp.tool(annotations=READ_ONLY)
def get_escalation_matrix() -> dict:
    """Get the severity rubric, routing rules per category, outbound-call rules and what partner updates may
    and may not promise. Apply it to choose severity, owner and whether a call is needed."""
    return T.get_escalation_matrix()


@mcp.tool(annotations=ToolAnnotations(readOnlyHint=False, destructiveHint=False, openWorldHint=False))
def save_draft(
    ticket_id: TicketId,
    draft_type: Annotated[
        Literal["triage", "routing", "partner_update_technician", "partner_update_owner", "call_brief", "handoff"],
        Field(description="Which draft this is"),
    ],
    content: Annotated[str, Field(description="The draft, in Markdown")],
) -> dict:
    """Save a draft to outputs/<ticket>/ for a human to review. This never sends anything to anyone.
    Saving the same draft_type again replaces the earlier version."""
    return T.save_draft(ticket_id, draft_type, content)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
