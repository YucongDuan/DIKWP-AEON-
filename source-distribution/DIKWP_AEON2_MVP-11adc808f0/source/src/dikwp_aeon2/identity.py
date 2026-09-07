from __future__ import annotations

from dataclasses import dataclass, asdict, field
from typing import Dict, List, Optional


@dataclass
class IdentityNode:
    id: str
    label_cn: str
    substrate: str
    created_year: int
    status: str
    parents: List[str] = field(default_factory=list)
    causal_share_from_parents: Dict[str, float] = field(default_factory=dict)
    authorized_identity_claim: str = "UNSPECIFIED"


class IdentityLineageDAG:
    def __init__(self) -> None:
        self.nodes: Dict[str, IdentityNode] = {}
        self.events: List[dict] = []

    def add_root(self, node_id: str, label_cn: str, substrate: str, year: int) -> None:
        if self.nodes:
            raise ValueError("root already exists")
        self.nodes[node_id] = IdentityNode(node_id, label_cn, substrate, year, "ACTIVE", [], {}, "ORIGINAL_BIOLOGICAL_PERSON")
        self.events.append({"type": "ROOT", "node": node_id, "year": year})

    def branch(self, parent_id: str, child_id: str, label_cn: str, substrate: str, year: int, causal_share: float) -> None:
        if parent_id not in self.nodes:
            raise KeyError(parent_id)
        if child_id in self.nodes:
            raise ValueError(child_id)
        claim = "BRANCH_DESCENDANT"
        self.nodes[child_id] = IdentityNode(
            child_id, label_cn, substrate, year, "ACTIVE", [parent_id], {parent_id: causal_share}, claim
        )
        self.events.append({"type": "BRANCH", "parent": parent_id, "child": child_id, "year": year, "causal_share": causal_share})

    def handover(self, source_id: str, target_id: str, year: int, share: float, reversible: bool) -> None:
        if source_id not in self.nodes or target_id not in self.nodes:
            raise KeyError("unknown node")
        self.nodes[target_id].causal_share_from_parents[source_id] = max(
            self.nodes[target_id].causal_share_from_parents.get(source_id, 0.0), share
        )
        if share >= 0.8 and reversible:
            self.nodes[target_id].authorized_identity_claim = "MIGRATION_CANDIDATE"
        self.events.append({"type": "HANDOVER", "source": source_id, "target": target_id, "year": year, "share": share, "reversible": reversible})

    def merge(self, parent_ids: List[str], child_id: str, label_cn: str, substrate: str, year: int, shares: Optional[Dict[str, float]] = None) -> None:
        for parent in parent_ids:
            if parent not in self.nodes:
                raise KeyError(parent)
        if child_id in self.nodes:
            raise ValueError(child_id)
        if shares is None:
            shares = {p: 1.0 / len(parent_ids) for p in parent_ids}
        self.nodes[child_id] = IdentityNode(child_id, label_cn, substrate, year, "ACTIVE", list(parent_ids), dict(shares), "MERGED_DESCENDANT")
        self.events.append({"type": "MERGE", "parents": parent_ids, "child": child_id, "year": year, "shares": shares})

    def to_dict(self) -> dict:
        return {
            "nodes": [asdict(node) for node in self.nodes.values()],
            "events": list(self.events),
        }
