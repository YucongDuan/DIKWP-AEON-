from __future__ import annotations

if __package__:
    from ._ui_presentation import localize_html as _ui_localize_html
else:
    from _ui_presentation import localize_html as _ui_localize_html


import csv
import hashlib
import html
import json
from pathlib import Path
from typing import List

from .models import ForecastContract, IdentityHypothesis, RouteSpec
from .simulator import route_decision_score


def write_json(path: Path, data) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(_ui_localize_html(json.dumps(data, ensure_ascii=False, indent=2)), encoding="utf-8")


def write_summary_csv(path: Path, summaries: List[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fields = ["route_id", "route_name_cn", "year", "runs", "decision_score", "mean_phenomenal_residual", "loss_rate", "top_claim"]
    with path.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for s in summaries:
            top_claim = max(s["claim_distribution"], key=s["claim_distribution"].get)
            writer.writerow({
                "route_id": s["route_id"],
                "route_name_cn": s["route_name_cn"],
                "year": s["year"],
                "runs": s["runs"],
                "decision_score": route_decision_score(s),
                "mean_phenomenal_residual": s["mean_phenomenal_residual"],
                "loss_rate": s["loss_rate"],
                "top_claim": top_claim,
            })


def _bar(value: float, label: str) -> str:
    pct = max(0, min(100, int(round(value * 100))))
    return f"<div class='metric'><div><span>{html.escape(label)}</span><b>{value:.3f}</b></div><div class='track'><i style='width:{pct}%'></i></div></div>"


def build_dashboard(
    path: Path,
    routes: List[RouteSpec],
    hypotheses: List[IdentityHypothesis],
    summaries: List[dict],
    forecasts: List[ForecastContract],
    handover_trace: List[dict],
    domain_comparison: List[dict],
) -> None:
    latest_year = max(s["year"] for s in summaries)
    latest = [s for s in summaries if s["year"] == latest_year]
    latest_sorted = sorted(latest, key=route_decision_score, reverse=True)
    route_rows = []
    for s in latest_sorted:
        top_claim = max(s["claim_distribution"], key=s["claim_distribution"].get)
        a = s["mean_axes"]
        route_rows.append(f"""
        <tr><td><b>{html.escape(s['route_name_cn'])}</b><small>{html.escape(s['route_id'])}</small></td><td>{route_decision_score(s):.3f}</td><td><code>{html.escape(top_claim)}</code></td>
        <td>{a['transform_fidelity']:.3f}</td><td>{a['causal_overlap']:.3f}</td><td>{a['viability_closure']:.3f}</td>
        <td>{s['mean_phenomenal_residual']:.3f}</td><td>{s['loss_rate']:.3f}</td></tr>""")
    forecast_cards = "".join(
        f"<article class='card forecast'><b>{html.escape(f.id)} · {f.close_year}</b><p>{html.escape(f.question_cn)}</p><strong>{f.seed_probability:.1%}</strong></article>"
        for f in forecasts
    )
    hypothesis_rows = "".join(
        f"<tr><td><b>{html.escape(h.name_cn)}</b></td><td>{html.escape(h.description)}</td></tr>" for h in hypotheses
    )
    domain_rows = "".join(
        f"<tr><th>{html.escape(row['dimension_cn'])}</th><td>{html.escape(row['biological_cn'])}</td><td>{html.escape(row['informational_cn'])}</td></tr>"
        for row in domain_comparison
    )
    handover_cards = "".join(
        f"""<article class='stage {'candidate' if h['migration_candidate'] else ''}'>
        <div class='stage-top'><b>{html.escape(h['stage_name_cn'])}</b><span>{h['artificial_authority']:.0%} 人工作者权</span></div>
        {_bar(h['causal_overlap'], '因果重叠')}{_bar(h['transform_fidelity'], '变换保真')}{_bar(h['reversibility'], '可逆性')}
        <footer>{'迁移候选门槛已满足' if h['migration_candidate'] else '尚不构成迁移候选'} · Φ残差 {h['phenomenal_residual']:.3f}</footer>
        </article>""" for h in handover_trace
    )
    year_blocks = []
    for year in sorted({s['year'] for s in summaries}):
        items = sorted([s for s in summaries if s['year'] == year], key=route_decision_score, reverse=True)[:4]
        lis = ''.join(f"<li><span>{html.escape(s['route_name_cn'])}</span><b>{route_decision_score(s):.3f}</b></li>" for s in items)
        year_blocks.append(f"<article class='card'><h3>{year}</h3><ol class='rank'>{lis}</ol></article>")

    document = f"""<!doctype html>
<html lang='zh-CN'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'>
<title>DIKWP-AEON² Dashboard</title>
<style>
:root{{--bg:#050914;--panel:#0b1528;--panel2:#101f38;--text:#edf4ff;--muted:#9fb0c9;--accent:#67e8f9;--accent2:#a78bfa;--line:#263a58;--good:#34d399;--warn:#fbbf24}}
*{{box-sizing:border-box}}body{{margin:0;background:radial-gradient(circle at 12% -10%,#1d3c5c 0,#080e1b 38%,#050914 75%);color:var(--text);font-family:system-ui,'Noto Sans CJK SC','Microsoft YaHei',sans-serif;line-height:1.55}}
main{{max-width:1280px;margin:auto;padding:42px 26px 80px}}h1{{font-size:clamp(38px,6vw,74px);margin:0;letter-spacing:-.04em}}h2{{margin-top:54px;font-size:28px}}h3{{margin:0 0 12px}}.sub{{color:var(--muted);font-size:19px;max-width:930px;margin:8px 0 24px}}.hero{{display:grid;grid-template-columns:1.4fr .8fr;gap:18px;align-items:stretch}}.note,.verdict{{border:1px solid var(--line);background:linear-gradient(145deg,#102440,#0a1527);padding:20px;border-radius:16px;box-shadow:0 20px 45px #0006}}.verdict b{{font-size:21px;color:var(--accent)}}.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px}}.card{{background:linear-gradient(145deg,#10213b,#0a1425);border:1px solid var(--line);padding:18px;border-radius:14px;box-shadow:0 12px 30px #0004}}.forecast strong{{display:block;color:var(--accent);font-size:25px}}table{{width:100%;border-collapse:collapse;background:#091427;border-radius:12px;overflow:hidden}}th,td{{padding:11px;border-bottom:1px solid var(--line);text-align:left;font-size:14px;vertical-align:top}}thead th{{background:#142844;position:sticky;top:0}}td small{{display:block;color:var(--muted)}}code{{color:#9ee7ff}}.pill{{display:inline-block;padding:5px 9px;border:1px solid #34577f;border-radius:999px;margin:3px;color:#c8e9ff;background:#0d1b30}}.stages{{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:13px}}.stage{{border:1px solid var(--line);background:#0b1729;border-radius:14px;padding:16px}}.stage.candidate{{border-color:var(--good);box-shadow:0 0 0 1px #34d39955 inset}}.stage-top{{display:flex;justify-content:space-between;gap:12px}}.stage-top span{{color:var(--accent)}}.stage footer{{color:var(--muted);margin-top:12px;font-size:13px}}.metric{{margin:10px 0}}.metric>div:first-child{{display:flex;justify-content:space-between;color:var(--muted);font-size:13px}}.track{{height:7px;background:#172944;border-radius:99px;overflow:hidden}}.track i{{display:block;height:100%;background:linear-gradient(90deg,var(--accent2),var(--accent))}}.rank{{padding-left:20px;margin:0}}.rank li{{display:flex;justify-content:space-between;gap:12px;padding:5px 0}}.rank span{{color:var(--muted)}}.domain th{{width:15%;color:var(--accent)}}.domain td{{width:42.5%}}.warning{{color:var(--warn)}}
@media(max-width:800px){{.hero{{grid-template-columns:1fr}}main{{padding:28px 14px 60px}}th,td{{min-width:120px}}}}
</style></head><body><main>
<h1>DIKWP-AEON²</h1><p class='sub'>信息生命永续、意识迁移与身份分叉操作系统。它把生物体永生、信息保存、人格仿真、数字后继、因果迁移和第一人称体验严格拆开。</p>
<section class='hero'><div class='note'><b>设计公理</b><p>信息不是脱离物理的幽灵。所谓信息体，必须通过具体计算、能源、存储、权限、感知、行动和关系基础设施持续生成自己。信息体永生不是“硬盘还在”，而是其语义—因果生成网仍能维护来源、修订目的、修复基质、管理分叉并对未来状态拥有作者权。</p></div><div class='verdict'><b>硬结论</b><p>破坏性扫描和并行复制默认只产生后继/分支。真正值得研究的迁移路线，是长期重叠、双向闭环、可逆微交接中的“因果作者权迁移”。即使达到迁移候选，Φ现象连续性残差仍永久保留。</p></div></section>
<h2>生物体永生与信息体永生</h2><div style='overflow:auto'><table class='domain'><thead><tr><th>维度</th><th>生物体永生</th><th>信息体永生</th></tr></thead><tbody>{domain_rows}</tbody></table></div>
<h2>{latest_year} 合成路线评估</h2><p class='warning'>下列数值是机制压力测试，不是现实成功率或医学预后。</p><div style='overflow:auto'><table><thead><tr><th>路线</th><th>决策分</th><th>主要身份声明</th><th>变换保真</th><th>因果重叠</th><th>生命闭包</th><th>Φ残差</th><th>损失率</th></tr></thead><tbody>{''.join(route_rows)}</tbody></table></div>
<h2>渐进因果管辖权交接（PCJH）</h2><p>迁移不是在某一刻复制全部内容，而是让新基质从“只预测”逐步成为“参与生成”，再成为“主要生成者”。每一步都要求可逆、可消融、可审计，并保持原生主体的否决权。</p><div class='stages'>{handover_cards}</div>
<h2>DIKWP 网状自我</h2><p>自我不是D→I→K→W→P流水线，而是25类有向变换、观察者/语境索引和可自修订元规则构成的动态网。信息体永生必须保存“如何形成新意义和新目的”，而非只保存旧答案。</p><div>{''.join(f"<span class='pill'>{s}→{t}</span>" for s in 'DIKWP' for t in 'DIKWP')}</div>
<h2>路线随时间的相对优先级</h2><div class='grid'>{''.join(year_blocks)}</div>
<h2>身份假说并行账本</h2><div style='overflow:auto'><table><thead><tr><th>假说</th><th>判断重点</th></tr></thead><tbody>{hypothesis_rows}</tbody></table></div>
<h2>预测合同</h2><div class='grid'>{forecast_cards}</div>
<h2>复现</h2><div class='card'><code>PYTHONPATH=src python -m dikwp_aeon2.cli --runs 250 --seed 7162026</code><br><code>PYTHONPATH=src python -m unittest discover -s tests -v</code></div>
</main></body></html>"""
    path.write_text(_ui_localize_html(document), encoding="utf-8")


def sha256_manifest(root: Path, output: Path) -> None:
    lines = []
    for path in sorted(p for p in root.rglob("*") if p.is_file() and p != output):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        lines.append(f"{digest}  {path.relative_to(root).as_posix()}")
    output.write_text(_ui_localize_html("\n".join(lines) + "\n"), encoding="utf-8")
