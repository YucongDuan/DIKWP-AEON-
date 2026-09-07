from __future__ import annotations

import json
import tempfile
import unittest
from pathlib import Path

from dikwp_aeon2.experiments import domain_comparison, falsification_suite
from dikwp_aeon2.gates import evaluate_gate
from dikwp_aeon2.handover import handover_summary, simulate_progressive_handover
from dikwp_aeon2.identity import IdentityLineageDAG
from dikwp_aeon2.mesh import SelfTransformationTensor, TransformRegistry
from dikwp_aeon2.models import ClaimClass, GateDecision, IdentityHypothesis, RouteSpec
from dikwp_aeon2.routes import classify_claim
from dikwp_aeon2.simulator import simulate_once


ROOT = Path(__file__).resolve().parents[1]


def load_routes():
    return [RouteSpec(**x) for x in json.loads((ROOT / "config/routes.json").read_text(encoding="utf-8"))]


def load_hypotheses():
    return [IdentityHypothesis(**x) for x in json.loads((ROOT / "config/identity_hypotheses.json").read_text(encoding="utf-8"))]


class AEON2Tests(unittest.TestCase):
    def test_all_25_dikwp_transformations_exist(self):
        registry = TransformRegistry()
        self.assertEqual(len(registry.operators), 25)
        self.assertAlmostEqual(registry.coverage((tuple(code.split("->")) for code in registry.operators)), 1.0)

    def test_transformation_tensor_has_25_values_and_degrades(self):
        base = SelfTransformationTensor(seed=7)
        copy = base.degraded_copy(retention=0.75, drift=0.02)
        self.assertEqual(len(base.values), 25)
        self.assertLess(base.fidelity(copy), 1.0)
        self.assertGreater(base.fidelity(copy), 0.5)

    def test_destructive_copy_is_not_migration_candidate(self):
        route = next(r for r in load_routes() if r.id == "R09_DESTRUCTIVE_SCAN_COPY")
        axes = dict(route.base_axes)
        for key in axes:
            axes[key] = 0.95
        axes["causal_overlap"] = 0.02
        axes["temporal_overlap"] = 0.02
        axes["reversibility"] = 0.01
        claim = classify_claim(route, axes)
        self.assertNotEqual(claim, ClaimClass.MIGRATION_CANDIDATE)
        gate, _ = evaluate_gate(route, axes)
        self.assertEqual(gate, GateDecision.BLOCK)

    def test_gradual_route_can_be_migration_candidate(self):
        route = next(r for r in load_routes() if r.id == "R07_GRADUAL_REPLACEMENT")
        axes = {k: 0.82 for k in route.base_axes}
        claim = classify_claim(route, axes)
        self.assertEqual(claim, ClaimClass.MIGRATION_CANDIDATE)

    def test_identity_is_a_dag_with_disclosed_branches(self):
        dag = IdentityLineageDAG()
        dag.add_root("A", "原生主体", "biological", 2026)
        dag.branch("A", "B", "分支B", "digital", 2035, 0.7)
        dag.branch("A", "C", "分支C", "robotic", 2035, 0.65)
        dag.merge(["B", "C"], "D", "合并后继", "distributed", 2040)
        data = dag.to_dict()
        self.assertEqual(len(data["nodes"]), 4)
        self.assertEqual(next(n for n in data["nodes"] if n["id"] == "D")["authorized_identity_claim"], "MERGED_DESCENDANT")

    def test_phenomenal_residual_never_zero(self):
        import random
        route = next(r for r in load_routes() if r.id == "R07_GRADUAL_REPLACEMENT")
        outcome = simulate_once(route, load_hypotheses(), 2100, random.Random(1))
        self.assertGreater(outcome.phenomenal_residual, 0.0)
        self.assertLessEqual(outcome.phenomenal_residual, 1.0)

    def test_handover_requires_late_overlap_stage(self):
        protocol = json.loads((ROOT / "config/handover_protocol.json").read_text(encoding="utf-8"))
        trace = simulate_progressive_handover(protocol)
        summary = handover_summary(trace)
        self.assertEqual(len(trace), 6)
        self.assertIn(summary["first_candidate_stage"], {"S4_PRIMARY", "S5_AUDITED_RETIREMENT", None})
        self.assertFalse(summary["phenomenal_continuity_certified"])

    def test_domains_are_explicitly_separated(self):
        rows = domain_comparison()
        self.assertGreaterEqual(len(rows), 8)
        self.assertNotEqual(rows[0]["biological_cn"], rows[0]["informational_cn"])

    def test_falsification_suite_is_not_only_behavioral(self):
        suite = falsification_suite()
        targets = {x["target"] for x in suite}
        self.assertIn("causal_overlap", targets)
        self.assertIn("viability_closure", targets)
        self.assertIn("phenomenal_residual", targets)

    def test_config_has_all_axes_for_every_route(self):
        axes = set(next(iter(load_routes())).base_axes)
        self.assertEqual(len(axes), 14)
        for route in load_routes():
            self.assertEqual(set(route.base_axes), axes)


if __name__ == "__main__":
    unittest.main()
