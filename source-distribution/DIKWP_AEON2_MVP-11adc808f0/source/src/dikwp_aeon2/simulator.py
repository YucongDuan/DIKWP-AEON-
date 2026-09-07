from __future__ import annotations

import math
import random
from collections import Counter, defaultdict
from dataclasses import asdict
from typing import Dict, Iterable, List, Tuple

from .gates import evaluate_gate
from .models import IdentityHypothesis, RouteOutcome, RouteSpec
from .routes import classify_claim, rationale_for_claim, score_hypothesis


def clamp(x: float) -> float:
    return max(0.0, min(1.0, x))


def evolve_axes(route: RouteSpec, target_year: int, rng: random.Random) -> Dict[str, float]:
    years = max(0, target_year - 2026)
    progress = max(0.0, rng.gauss(route.annual_progress_mean, route.annual_progress_sd))
    maturity = 1.0 - math.exp(-progress * years)
    axes: Dict[str, float] = {}
    for idx, (axis, base) in enumerate(route.base_axes.items()):
        ceiling = 0.58 + ((idx * 17 + len(route.id) * 7) % 38) / 100.0
        if axis in {"causal_overlap", "temporal_overlap"} and not route.overlap_possible:
            ceiling = min(ceiling, 0.20)
        if axis == "reversibility" and route.destructive:
            ceiling = min(ceiling, 0.12)
        if axis == "viability_closure" and not route.active_self_maintenance:
            ceiling = min(ceiling, 0.45)
        if axis == "substrate_resilience" and route.category in {"archive", "emulation"}:
            ceiling = min(ceiling, 0.64)
        noise = rng.gauss(0.0, 0.035 + 0.02 * maturity)
        axes[axis] = clamp(base + (ceiling - base) * maturity + noise)
    # coupled improvements: transformation fidelity requires more than content capture.
    axes["transform_fidelity"] = min(axes["transform_fidelity"], axes["content_fidelity"] + 0.08)
    axes["meta_rule_fidelity"] = min(axes["meta_rule_fidelity"], axes["transform_fidelity"] + 0.02)
    # Embodiment and valence are difficult for disembodied routes.
    if route.category in {"archive", "emulation", "scan_copy"}:
        axes["embodiment"] *= 0.72
        axes["valence_continuity"] *= 0.78
    # progressive handover improves authorship only with overlap.
    if route.overlap_possible:
        axes["self_authorship"] = clamp(axes["self_authorship"] + 0.10 * maturity)
        axes["causal_overlap"] = clamp(axes["causal_overlap"] + 0.12 * maturity)
    return axes


def simulate_once(route: RouteSpec, hypotheses: Iterable[IdentityHypothesis], year: int, rng: random.Random) -> RouteOutcome:
    axes = evolve_axes(route, year, rng)
    loss_risk = 0.005 + (0.11 if route.destructive else 0.0) + (0.04 if axes["substrate_resilience"] < 0.45 else 0.0)
    loss_event = rng.random() < loss_risk
    if loss_event:
        for axis in axes:
            axes[axis] *= rng.uniform(0.15, 0.55)
    claim = classify_claim(route, axes)
    scores = {h.id: round(score_hypothesis(axes, h), 4) for h in hypotheses}
    # phenomenal residual never reaches zero; higher evidence lowers but does not remove it.
    evidence = 0.24 * axes["valence_continuity"] + 0.20 * axes["embodiment"] + 0.18 * axes["causal_overlap"] + 0.18 * axes["temporal_overlap"] + 0.20 * axes["meta_rule_fidelity"]
    phenomenal_residual = clamp(0.98 - 0.58 * evidence)
    gate, gate_reasons = evaluate_gate(route, axes, consent=True, disclosed_fork=True)
    fork_count = 1
    if route.creates_parallel_instance:
        fork_count = 2 + (1 if rng.random() < 0.18 else 0)
    reasons = rationale_for_claim(route, axes, claim) + gate_reasons
    return RouteOutcome(route.id, year, {k: round(v, 4) for k, v in axes.items()}, scores, claim, round(phenomenal_residual, 4), gate, fork_count, loss_event, reasons)


def run_monte_carlo(routes: List[RouteSpec], hypotheses: List[IdentityHypothesis], years: List[int], runs_per_route_year: int, seed: int) -> Tuple[List[dict], List[dict]]:
    rng = random.Random(seed)
    summaries: List[dict] = []
    examples: List[dict] = []
    for year in years:
        for route in routes:
            outcomes = [simulate_once(route, hypotheses, year, rng) for _ in range(runs_per_route_year)]
            claim_counts = Counter(o.claim_class.value for o in outcomes)
            gate_counts = Counter(o.gate.value for o in outcomes)
            mean_axes = {axis: round(sum(o.axes[axis] for o in outcomes) / len(outcomes), 4) for axis in outcomes[0].axes}
            mean_hyp = {h.id: round(sum(o.hypothesis_scores[h.id] for o in outcomes) / len(outcomes), 4) for h in hypotheses}
            summaries.append({
                "route_id": route.id,
                "route_name_cn": route.name_cn,
                "year": year,
                "runs": len(outcomes),
                "mean_axes": mean_axes,
                "mean_hypothesis_scores": mean_hyp,
                "claim_distribution": {k: round(v / len(outcomes), 4) for k, v in sorted(claim_counts.items())},
                "gate_distribution": {k: round(v / len(outcomes), 4) for k, v in sorted(gate_counts.items())},
                "mean_phenomenal_residual": round(sum(o.phenomenal_residual for o in outcomes) / len(outcomes), 4),
                "loss_rate": round(sum(1 for o in outcomes if o.loss_event) / len(outcomes), 4),
            })
            examples.append(outcomes[0].to_dict())
    return summaries, examples


def route_decision_score(summary: dict) -> float:
    a = summary["mean_axes"]
    # Used only for route planning, not as proof of identity.
    benefit = (
        0.18 * a["transform_fidelity"] + 0.14 * a["meta_rule_fidelity"] + 0.15 * a["causal_overlap"]
        + 0.12 * a["temporal_overlap"] + 0.10 * a["self_authorship"] + 0.09 * a["embodiment"]
        + 0.09 * a["viability_closure"] + 0.07 * a["substrate_resilience"] + 0.06 * a["reversibility"]
    )
    penalty = 0.18 * summary["loss_rate"] + 0.10 * max(0.0, 0.55 - a["fork_control"])
    return round(benefit - penalty, 4)
