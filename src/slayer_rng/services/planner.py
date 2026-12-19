"""Split a meter EXP budget over the items worth selecting."""

from dataclasses import dataclass

from ..core.models import SlayerItem, SlayerType
from ..data.items import ITEM_DATA
from .valuation import raw_meter_value

_EPSILON = 1e-9


@dataclass(frozen=True)
class SelectionStep:
    skyblock_id: str
    name: str
    pool: str
    start_exp: float
    end_exp: float
    guaranteed: bool


def _step(item: SlayerItem, start_exp: float, span: float, guaranteed: bool) -> SelectionStep:
    return SelectionStep(item.skyblock_id, item.name, item.pool, start_exp, start_exp + span, guaranteed)


def build_selection_plan(slayer: SlayerType, total_meter_exp: float) -> list[SelectionStep]:
    """Select each item once, best value first; leftover EXP goes to the best item."""
    value_by_id = raw_meter_value(slayer)
    ranked = sorted(ITEM_DATA[slayer], key=lambda item: value_by_id[item.skyblock_id], reverse=True)
    pending = list(ranked)

    plan: list[SelectionStep] = []
    position = 0.0
    budget_left = total_meter_exp
    last_pool: str | None = None

    while budget_left > _EPSILON and pending:
        item = next((it for it in pending if it.pool != last_pool or it.pool == ""), pending[0])
        pending.remove(item)

        span = min(item.required_exp, budget_left)
        plan.append(_step(item, position, span, guaranteed=span >= item.required_exp - _EPSILON))
        position += span
        budget_left -= span
        last_pool = item.pool

    if budget_left > _EPSILON:
        plan.append(_step(ranked[0], position, budget_left, guaranteed=False))
    return plan
