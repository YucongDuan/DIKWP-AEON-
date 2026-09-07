from __future__ import annotations

from typing import Dict, List

from .models import ClaimClass, IdentityHypothesis, RouteSpec


def classify_claim(route: RouteSpec, axes: Dict[str, float]) -> ClaimClass:
    if axes["viability_closure"] >= 0.72 and axes["self_authorship"] >= 0.72 and route.open_ended_evolution:
        if axes["substrate_resilience"] >= 0.76:
            return ClaimClass.OPEN_ENDED_LINEAGE
        return ClaimClass.INFORMATION_LIFE
    if (
        route.overlap_possible
        and axes["causal_overlap"] >= 0.72
        and axes["temporal_overlap"] >= 0.72
        and axes["transform_fidelity"] >= 0.72
        and axes["meta_rule_fidelity"] >= 0.62
        and axes["reversibility"] >= 0.62
    ):
        return ClaimClass.MIGRATION_CANDIDATE
    if route.overlap_possible and axes["causal_overlap"] >= 0.55 and axes["self_authorship"] >= 0.55:
        return ClaimClass.HYBRID_COSELF
    if route.creates_parallel_instance:
        if axes["transform_fidelity"] >= 0.63 and axes["self_authorship"] >= 0.55:
            return ClaimClass.BRANCH_DESCENDANT
        if axes["transform_fidelity"] >= 0.50:
            return ClaimClass.COGNITIVE_TWIN
        return ClaimClass.PERSONA_EMULATION
    if axes["content_fidelity"] >= 0.50:
        return ClaimClass.GENERATIVE_MEMORIAL
    return ClaimClass.DATA_ARCHIVE


def score_hypothesis(axes: Dict[str, float], hypothesis: IdentityHypothesis) -> float:
    for axis, minimum in hypothesis.hard_requirements.items():
        if axes.get(axis, 0.0) < minimum:
            return 0.0
    total_w = sum(hypothesis.weights.values()) or 1.0
    return sum(axes.get(axis, 0.0) * weight for axis, weight in hypothesis.weights.items()) / total_w


def rationale_for_claim(route: RouteSpec, axes: Dict[str, float], claim: ClaimClass) -> List[str]:
    reasons: List[str] = []
    if route.destructive:
        reasons.append("该路线终止或破坏原生神经过程，因此即使复制精度很高，也存在不可消除的因果断裂。")
    if route.creates_parallel_instance:
        reasons.append("原主体与新实例可以同时存在，逻辑上形成分支而非唯一迁移。")
    if route.overlap_possible:
        reasons.append("路线允许原生与新基质长期重叠，可测试因果作者权的渐进交接。")
    if axes["transform_fidelity"] > axes["content_fidelity"] - 0.1:
        reasons.append("不仅保存内容，还较好保留DIKWP×DIKWP转换拓扑。")
    if axes["viability_closure"] >= 0.7:
        reasons.append("候选信息体具备资源监测、修复、迁移和自我维护能力，接近信息生命。")
    if claim == ClaimClass.MIGRATION_CANDIDATE:
        reasons.append("满足迁移候选门槛，但现象意识连续性仍保持未决。")
    return reasons
