from __future__ import annotations

import argparse
import json
from dataclasses import asdict
from pathlib import Path

from .identity import IdentityLineageDAG
from .experiments import domain_comparison, falsification_suite
from .handover import handover_summary, simulate_progressive_handover
from .mesh import SelfTransformationTensor, TransformRegistry
from .models import ForecastContract, IdentityHypothesis, RouteSpec
from .reporting import build_dashboard, sha256_manifest, write_json, write_summary_csv
from .simulator import run_monte_carlo


def load_dataclasses(path: Path, cls):
    return [cls(**item) for item in json.loads(path.read_text(encoding="utf-8"))]


def build_identity_demo() -> dict:
    dag = IdentityLineageDAG()
    dag.add_root("BIO-DYC-2026", "段玉聪生物主体（合成示例）", "biological", 2026)
    dag.branch("BIO-DYC-2026", "TWIN-DYC-2032", "语义因果数字孪生", "cloud+local", 2032, 0.58)
    dag.branch("BIO-DYC-2026", "COS-DYC-2038", "闭环外脑共我", "neural+digital hybrid", 2038, 0.72)
    dag.handover("BIO-DYC-2026", "COS-DYC-2038", 2042, 0.84, True)
    dag.branch("COS-DYC-2038", "LINEAGE-A-2048", "信息生命分支A", "distributed digital", 2048, 0.79)
    dag.branch("COS-DYC-2038", "LINEAGE-B-2048", "信息生命分支B", "embodied robotic", 2048, 0.76)
    return dag.to_dict()


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="DIKWP-AEON² research simulator")
    parser.add_argument("--runs", type=int, default=250, help="runs per route-year")
    parser.add_argument("--seed", type=int, default=7162026)
    parser.add_argument("--root", default=None)
    args = parser.parse_args(argv)

    root = Path(args.root) if args.root else Path(__file__).resolve().parents[2]
    routes = load_dataclasses(root / "config/routes.json", RouteSpec)
    hypotheses = load_dataclasses(root / "config/identity_hypotheses.json", IdentityHypothesis)
    forecasts = load_dataclasses(root / "config/prediction_contracts.json", ForecastContract)
    handover_protocol = json.loads((root / "config/handover_protocol.json").read_text(encoding="utf-8"))
    years = [2030, 2040, 2060, 2100]
    summaries, examples = run_monte_carlo(routes, hypotheses, years, args.runs, args.seed)

    out = root / "outputs"
    out.mkdir(exist_ok=True)
    registry = TransformRegistry()
    baseline = SelfTransformationTensor(seed=7)
    write_json(out / "transform_registry.json", registry.to_list())
    write_json(out / "baseline_self_transformation_tensor.json", baseline.to_dict())
    write_json(out / "route_summaries.json", summaries)
    write_summary_csv(out / "route_summaries.csv", summaries)
    write_json(out / "example_outcomes.json", examples)
    write_json(out / "identity_lineage_demo.json", build_identity_demo())
    handover_trace = simulate_progressive_handover(handover_protocol)
    write_json(out / "handover_trace.json", handover_trace)
    write_json(out / "handover_summary.json", handover_summary(handover_trace))
    write_json(out / "falsification_suite.json", falsification_suite())
    write_json(out / "domain_comparison.json", domain_comparison())
    write_json(out / "forecast_contracts.json", [f.to_dict() for f in forecasts])
    build_dashboard(out / "dashboard.html", routes, hypotheses, summaries, forecasts, handover_trace, domain_comparison())
    write_json(out / "RUN_PROOF.json", {
        "system": "DIKWP-AEON2",
        "version": "1.0.0",
        "seed": args.seed,
        "runs_per_route_year": args.runs,
        "routes": len(routes),
        "years": years,
        "total_trials": len(routes) * len(years) * args.runs,
        "dikwp_primitive_transformations": 25,
        "phenomenal_continuity_certification": "PROHIBITED_BY_DESIGN",
    })
    sha256_manifest(root, root / "MANIFEST.sha256")
    print(json.dumps({"outputs": str(out), "total_trials": len(routes) * len(years) * args.runs}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
