"""Split a meter EXP budget over the items worth selecting."""

from dataclasses import dataclass

from ..core.models import SlayerItem
from ..core.setup import SlayerSetup
from ..data.items import items_for_tier
from .valuation import raw_meter_value

_EPSILON = 1e-9


@dataclass(frozen=True)
class SelectionStep:
    skyblock_id: str
    name: str
    start_exp: float
    end_exp: float
    guaranteed: bool


def _step(item: SlayerItem, start_exp: float, span: float, guaranteed: bool) -> SelectionStep:
    return SelectionStep(item.skyblock_id, item.name, start_exp, start_exp + span, guaranteed)


def build_selection_plan(setup: SlayerSetup, total_meter_exp: float) -> list[SelectionStep]:
    """Select each item once, best value first; leftover EXP goes to the best item."""
    value_by_id = raw_meter_value(setup)
    ranked = sorted(
        items_for_tier(setup.slayer, setup.tier), key=lambda item: value_by_id[item.skyblock_id], reverse=True
    )

    plan: list[SelectionStep] = []
    position = 0.0
    budget_left = total_meter_exp
    for item in ranked:
        if budget_left <= _EPSILON:
            return plan
        required_exp = item.required_exp(setup.completed_tier)
        span = min(required_exp, budget_left)
        plan.append(_step(item, position, span, guaranteed=span >= required_exp - _EPSILON))
        position += span
        budget_left -= span

    if budget_left > _EPSILON:
        plan.append(_step(ranked[0], position, budget_left, guaranteed=False))
    return plan
