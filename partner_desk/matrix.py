"""Load and validate the escalation matrix (data/escalation_matrix.yaml)."""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import yaml
from pydantic import BaseModel, ConfigDict, model_validator

from partner_desk import DATA_DIR

MATRIX_PATH = DATA_DIR / "escalation_matrix.yaml"

Severity = Literal["Critical", "High", "Medium", "Low", "Informational"]
SEVERITY_ORDER: tuple[str, ...] = ("Critical", "High", "Medium", "Low", "Informational")


class _Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class Meta(_Strict):
    status: str
    version: float | str
    disclaimer: str


class Team(_Strict):
    name: str
    owns: str


class SeverityLevel(_Strict):
    level: Severity
    definition: str
    criteria: list[str]
    examples: list[str]
    partner_update_within: str
    next_check: str
    outbound_call: Literal["required", "recommended", "optional", "not_needed"]


class SeverityModifiers(_Strict):
    raise_one_level_when: list[str] = []
    never_lower_because: list[str] = []


class Category(_Strict):
    description: str
    default_severity: Severity
    owner: str
    comms_owner: str = "soc_support"
    also_notify: list[str] = []
    rule: str = ""
    escalate_when: list[str] = []
    escalated_severity: Severity | None = None
    escalated_owner: str | None = None
    feedback_to: str | None = None


class OutboundCall(_Strict):
    required_when: list[str]
    recommended_when: list[str] = []
    offer_when: list[str] = []
    call_prep_brief_for: list[Severity]


class PartnerCommitments(_Strict):
    may_promise: list[str]
    never_promise: list[str]


class EscalationMatrix(_Strict):
    meta: Meta
    teams: dict[str, Team]
    severity_levels: list[SeverityLevel]
    severity_modifiers: SeverityModifiers
    confidence_levels: dict[Literal["high", "medium", "low"], str]
    categories: dict[str, Category]
    outbound_call: OutboundCall
    partner_commitments: PartnerCommitments

    @model_validator(mode="after")
    def _check_references(self) -> "EscalationMatrix":
        levels = [s.level for s in self.severity_levels]
        if tuple(levels) != SEVERITY_ORDER:
            raise ValueError(f"severity_levels must be listed in order {SEVERITY_ORDER}, got {levels}")
        for name, cat in self.categories.items():
            for field in ("owner", "comms_owner", "escalated_owner", "feedback_to"):
                team = getattr(cat, field)
                if team is not None and team not in self.teams:
                    raise ValueError(f"category {name!r}: {field} {team!r} is not a defined team")
            for team in cat.also_notify:
                if team not in self.teams:
                    raise ValueError(f"category {name!r}: also_notify {team!r} is not a defined team")
            if cat.escalate_when and cat.escalated_owner is None and cat.escalated_severity is None:
                raise ValueError(f"category {name!r}: escalate_when set but no escalated_owner or escalated_severity")
        return self

    def level(self, severity: str) -> SeverityLevel:
        return next(s for s in self.severity_levels if s.level == severity)


def load_matrix(path: Path = MATRIX_PATH) -> EscalationMatrix:
    with path.open(encoding="utf-8") as f:
        return EscalationMatrix.model_validate(yaml.safe_load(f))
