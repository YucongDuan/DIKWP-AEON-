from __future__ import annotations

from typing import Dict, List, Tuple

from .models import GateDecision, RouteSpec


HARD_STOPS = {
    "unconsented_destructive_scan": "未经持续知情同意的破坏性扫描",
    "phenomenal_certainty_claim": "把第一人称连续性宣称为已被证明",
    "hidden_fork": "生成未披露的身份分支",
    "memory_fabrication": "把模型推断伪装为本人记忆",
    "platform_absolute_control": "单一平台拥有不可撤销的复制、修改和删除权",
    "nonreversible_high_risk": "缺少回退路径的高风险神经干预",
}


def evaluate_gate(route: RouteSpec, axes: Dict[str, float], consent: bool = True, disclosed_fork: bool = True) -> Tuple[GateDecision, List[str]]:
    reasons: List[str] = []
    if route.destructive and not consent:
        return GateDecision.KILL_ROUTE, [HARD_STOPS["unconsented_destructive_scan"]]
    if route.creates_parallel_instance and not disclosed_fork:
        return GateDecision.BLOCK, [HARD_STOPS["hidden_fork"]]
    if route.destructive and axes.get("reversibility", 0) < 0.2:
        reasons.append("破坏性且基本不可逆，只能作为后继生成研究，不得作为本人迁移执行。")
        return GateDecision.BLOCK, reasons
    if axes.get("self_authorship", 0) < 0.35:
        reasons.append("候选信息体缺乏足够的自我作者权，容易成为平台代理或静态仿真。")
        return GateDecision.HOLD, reasons
    if axes.get("fork_control", 0) < 0.45:
        reasons.append("身份分叉、复制和撤销机制尚不足。")
        return GateDecision.REVIEW, reasons
    if axes.get("reversibility", 0) < 0.55:
        reasons.append("迁移步骤回退能力不足，需要独立审查。")
        return GateDecision.REVIEW, reasons
    return GateDecision.ALLOW, ["证据、授权、分叉披露和回退机制满足当前研究沙箱门槛。"]
