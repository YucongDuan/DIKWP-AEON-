from __future__ import annotations

from dataclasses import dataclass, asdict
from typing import Dict, Iterable, List, Tuple

from .models import DIKWP_TYPES


@dataclass(frozen=True)
class TransformOperator:
    source: str
    target: str
    name_cn: str
    description_cn: str

    @property
    def code(self) -> str:
        return f"{self.source}->{self.target}"


_OPERATOR_NAMES = {
    "D": "数据",
    "I": "信息",
    "K": "知识",
    "W": "智慧/价值",
    "P": "目的",
}


class TransformRegistry:
    """All 25 DIKWP×DIKWP primitives; no privileged hierarchy."""

    def __init__(self) -> None:
        self.operators: Dict[str, TransformOperator] = {}
        for source in DIKWP_TYPES:
            for target in DIKWP_TYPES:
                name = f"{_OPERATOR_NAMES[source]}到{_OPERATOR_NAMES[target]}"
                desc = self._description(source, target)
                op = TransformOperator(source, target, name, desc)
                self.operators[op.code] = op

    @staticmethod
    def _description(source: str, target: str) -> str:
        if source == target:
            return f"在同类{_OPERATOR_NAMES[source]}资源内部进行校正、分裂、合并、压缩或版本更新。"
        examples = {
            ("P", "D"): "目的选择应采集、忽略或重新测量的数据。",
            ("D", "P"): "由行为和生理数据提出候选目的，但必须保留投射风险。",
            ("W", "D"): "价值和福利要求新增观测、损害与胁迫指标。",
            ("K", "I"): "从因果模型导出可检验的关系、特征与差异。",
            ("I", "P"): "把未解释的结构差异编译为研究目的或行动请求。",
            ("P", "W"): "目的暴露长期后果、受益者、受损者与不可逆性。",
            ("W", "P"): "价值冲突暂停、拆分、重写或撤销既有目的。",
            ("K", "P"): "知识模型为目的提供可行路径与边界条件。",
            ("P", "K"): "目的决定建立何种知识模型与反事实。",
            ("I", "K"): "从稳定关系构建可检验的因果或预测模型。",
            ("K", "D"): "知识提出新的实验、传感器和判别数据。",
        }
        return examples.get((source, target), f"将{_OPERATOR_NAMES[source]}资源在特定观察者、语境和尺度下转换为{_OPERATOR_NAMES[target]}资源。")

    def coverage(self, paths: Iterable[Tuple[str, str]]) -> float:
        used = {f"{s}->{t}" for s, t in paths if s in DIKWP_TYPES and t in DIKWP_TYPES}
        return len(used) / 25.0

    def to_list(self) -> List[dict]:
        return [asdict(op) | {"code": op.code} for op in self.operators.values()]


class SelfTransformationTensor:
    """Observer/context indexed transformation signature of an informational self."""

    def __init__(self, seed: int = 0) -> None:
        # deterministic base signature; values are illustrative normalized weights.
        self.values: Dict[str, float] = {}
        for i, s in enumerate(DIKWP_TYPES):
            for j, t in enumerate(DIKWP_TYPES):
                # diagonal is not automatically privileged; weights encode a synthetic person-specific profile.
                raw = 0.38 + ((i * 11 + j * 7 + seed * 3) % 41) / 100.0
                self.values[f"{s}->{t}"] = min(0.95, raw)

    def fidelity(self, other: "SelfTransformationTensor") -> float:
        diffs = [abs(self.values[k] - other.values.get(k, 0.0)) for k in self.values]
        return max(0.0, 1.0 - sum(diffs) / len(diffs))

    def degraded_copy(self, retention: float, drift: float = 0.0) -> "SelfTransformationTensor":
        out = SelfTransformationTensor()
        out.values = {}
        for idx, (key, value) in enumerate(self.values.items()):
            direction = -1 if idx % 2 else 1
            out.values[key] = min(1.0, max(0.0, value * retention + direction * drift))
        return out

    def to_dict(self) -> Dict[str, float]:
        return dict(self.values)
