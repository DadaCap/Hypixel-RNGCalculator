from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from .valuation import raw_meter_value
from ..core.models import SlayerType
from ..data.items import ITEM_DATA


@dataclass(frozen=True)
class SelectionStep:
    skyblock_id: str
    name: str
    pool: str
    start_exp: float
    end_exp: float
    guaranteed: bool


def build_selection_plan(sType: SlayerType, total_meter_exp: float) -> List[SelectionStep]:
    cpe_by_id = raw_meter_value(sType)
    pending = sorted(ITEM_DATA[sType], key=lambda i: cpe_by_id.get(i.skyblock_id, 0.0), reverse=True)

    plan: List[SelectionStep] = []
    position = 0.0
    budget_left = total_meter_exp
    last_pool: Optional[str] = None

    while budget_left > 1e-9 and pending:
        candidate = next((it for it in pending if it.pool != last_pool or it.pool == ""), pending[0])
        pending.remove(candidate)

        span = min(candidate.required_exp, budget_left)
        plan.append(SelectionStep(
            skyblock_id=candidate.skyblock_id,
            name=candidate.name,
            pool=candidate.pool,
            start_exp=position,
            end_exp=position + span,
            guaranteed=span >= candidate.required_exp - 1e-9,
        ))
        position += span
        budget_left -= span
        last_pool = candidate.pool

    if budget_left > 1e-9 and not pending:
        best = max(ITEM_DATA[sType], key=lambda i: cpe_by_id.get(i.skyblock_id, 0.0))
        plan.append(SelectionStep(
            skyblock_id=best.skyblock_id,
            name=best.name,
            pool=best.pool,
            start_exp=position,
            end_exp=position + budget_left,
            guaranteed=False,
        ))

    return plan
