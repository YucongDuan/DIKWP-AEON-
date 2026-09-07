from __future__ import annotations

from typing import Dict, List


def simulate_progressive_handover(protocol: dict) -> List[dict]:
    """Create a deterministic, auditable handover trace.

    The trace is an engineering scaffold, not evidence that subjective experience moved.
    """
    trace: List[dict] = []
    for idx, stage in enumerate(protocol["stages"]):
        artificial_authority = float(stage["artificial_authority"])
        # Overlap peaks during co-control and then falls only after audited retirement.
        if idx <= 3:
            causal_overlap = min(0.90, 0.16 + idx * 0.22)
        else:
            causal_overlap = max(0.58, 0.88 - (idx - 3) * 0.10)
        temporal_overlap = min(0.92, 0.22 + idx * 0.14)
        transform_fidelity = min(0.91, 0.38 + idx * 0.10)
        meta_rule_fidelity = min(0.84, 0.27 + idx * 0.105)
        reversibility = max(0.44, 0.98 - idx * 0.09)
        self_authorship = min(0.91, 0.34 + idx * 0.115)
        phenomenal_residual = max(0.50, 0.96 - 0.33 * (
            0.24 * causal_overlap
            + 0.22 * temporal_overlap
            + 0.18 * transform_fidelity
            + 0.16 * meta_rule_fidelity
            + 0.12 * self_authorship
            + 0.08 * reversibility
        ))
        qualifies = (
            idx >= 4
            and causal_overlap >= 0.72
            and temporal_overlap >= 0.72
            and transform_fidelity >= 0.72
            and meta_rule_fidelity >= 0.62
            and reversibility >= 0.55
        )
        trace.append({
            "stage_id": stage["id"],
            "stage_name_cn": stage["name_cn"],
            "artificial_authority": round(artificial_authority, 3),
            "causal_overlap": round(causal_overlap, 3),
            "temporal_overlap": round(temporal_overlap, 3),
            "transform_fidelity": round(transform_fidelity, 3),
            "meta_rule_fidelity": round(meta_rule_fidelity, 3),
            "reversibility": round(reversibility, 3),
            "self_authorship": round(self_authorship, 3),
            "migration_candidate": qualifies,
            "phenomenal_residual": round(phenomenal_residual, 3),
            "requirements_cn": list(stage.get("requirements_cn", [])),
        })
    return trace


def handover_summary(trace: List[dict]) -> Dict[str, object]:
    candidates = [t for t in trace if t["migration_candidate"]]
    return {
        "first_candidate_stage": candidates[0]["stage_id"] if candidates else None,
        "first_candidate_name_cn": candidates[0]["stage_name_cn"] if candidates else None,
        "phenomenal_continuity_certified": False,
        "principle_cn": "只有产生下一状态的因果作者权在长期重叠、双向闭环和可逆审计中逐步交接，才可称迁移候选；即便如此，第一人称连续仍不被认证。",
    }
