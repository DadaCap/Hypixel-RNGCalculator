"""Split a meter EXP budget over the items worth selecting."""

from dataclasses import dataclass

from ..core.models import MeterDrop
from ..core.setup import MeterSetup
from .valuation import raw_meter_value

_EPSILON = 1e-9


@dataclass(frozen=True)
class SelectionStep:
    skyblock_id: str
    name: str
    start_exp: float
    end_exp: float
    guaranteed: bool


def _step(drop: MeterDrop, start_exp: float, span: float, guaranteed: bool) -> SelectionStep:
    return SelectionStep(drop.skyblock_id, drop.name, start_exp, start_exp + span, guaranteed)


def build_selection_plan(setup: MeterSetup, total_meter_exp: float) -> list[SelectionStep]:
    """Select each item once, best value first; leftover EXP goes to the best item."""
    value_by_id = raw_meter_value(setup)
    ranked = sorted(setup.drops(), key=lambda drop: value_by_id[drop.skyblock_id], reverse=True)

    plan: list[SelectionStep] = []
    position = 0.0
    budget_left = total_meter_exp
    for drop in ranked:
        if budget_left <= _EPSILON:
            return plan
        span = min(drop.required_exp, budget_left)
        plan.append(_step(drop, position, span, guaranteed=span >= drop.required_exp - _EPSILON))
        position += span
        budget_left -= span

    if budget_left > _EPSILON:
        plan.append(_step(ranked[0], position, budget_left, guaranteed=False))
    return plan
