"""One module per ticket. Each exposes TICKET_ID, SOURCES, IP_INTEL and generate(rng)."""

from partner_desk.scenarios import t001, t002, t003, t004, t005, t006, t007

SCENARIOS = {m.TICKET_ID: m for m in (t001, t002, t003, t004, t005, t006, t007)}
