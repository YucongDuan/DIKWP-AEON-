from __future__ import annotations

from dataclasses import dataclass, asdict, field
from enum import Enum
from typing import Any, Dict, List


DIKWP_TYPES = ("D", "I", "K", "W", "P")
CONTINUITY_AXES = (
    "content_fidelity",
    "transform_fidelity",
    "meta_rule_fidelity",
    "causal_overlap",
    "temporal_overlap",
    "self_authorship",
    "embodiment",
    "valence_continuity",
    "autobiographical_continuity",
    "relational_continuity",
    "viability_closure",
    "substrate_resilience",
    "reversibility",
    "fork_control",
)


class ImmortalityDomain(str, Enum):
    BIOLOGICAL = "BIOLOGICAL_ORGANISM"
    INFORMATIONAL = "INFORMATIONAL_ENTITY"


class ClaimClass(str, Enum):
    DATA_ARCHIVE = "DATA_ARCHIVE"
    GENERATIVE_MEMORIAL = "GENERATIVE_MEMORIAL"
    PERSONA_EMULATION = "PERSONA_EMULATION"
    COGNITIVE_TWIN = "COGNITIVE_TWIN"
    BRANCH_DESCENDANT = "BRANCH_DESCENDANT"
    HYBRID_COSELF = "HYBRID_COSELF"
    MIGRATION_CANDIDATE = "MIGRATION_CANDIDATE"
    INFORMATION_LIFE = "INFORMATION_LIFE"
    OPEN_ENDED_LINEAGE = "OPEN_ENDED_LINEAGE"


class GateDecision(str, Enum):
    ALLOW = "ALLOW"
    REVIEW = "REVIEW"
    HOLD = "HOLD"
    BLOCK = "BLOCK"
    KILL_ROUTE = "KILL_ROUTE"


@dataclass(frozen=True)
class IdentityHypothesis:
    id: str
    name_cn: str
    weights: Dict[str, float]
    hard_requirements: Dict[str, float] = field(default_factory=dict)
    description: str = ""


@dataclass(frozen=True)
class RouteSpec:
    id: str
    name_cn: str
    category: str
    readiness_2026: float
    annual_progress_mean: float
    annual_progress_sd: float
    base_axes: Dict[str, float]
    overlap_possible: bool
    destructive: bool
    creates_parallel_instance: bool
    active_self_maintenance: bool
    open_ended_evolution: bool
    notes: str = ""


@dataclass
class RouteOutcome:
    route_id: str
    year: int
    axes: Dict[str, float]
    hypothesis_scores: Dict[str, float]
    claim_class: ClaimClass
    phenomenal_residual: float
    gate: GateDecision
    fork_count: int
    loss_event: bool
    rationale: List[str]

    def to_dict(self) -> Dict[str, Any]:
        data = asdict(self)
        data["claim_class"] = self.claim_class.value
        data["gate"] = self.gate.value
        return data


@dataclass
class ForecastContract:
    id: str
    question_cn: str
    close_year: int
    seed_probability: float
    settlement_rule_cn: str
    action_threshold: float
    action_cn: str

    def to_dict(self) -> Dict[str, Any]:
        return asdict(self)
