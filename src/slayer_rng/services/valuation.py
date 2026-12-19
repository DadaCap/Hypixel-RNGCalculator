"""Coin value of selecting each item on the RNG meter."""

from ..core.models import MeterDrop
from ..core.probability import expected_kills, selected_survival_curve
from ..core.setup import MeterSetup
from ..core.strategy import search_activate_point, search_deselect_point
from .prices import PriceBundle, get_prices, price_for


def drop_value(drop: MeterDrop, prices: PriceBundle) -> float:
    """Coins gained from the drop; one that costs more than it sells for is left unclaimed."""
    return max(0.0, drop.amount * price_for(drop, prices) - drop.cost)


def coins_per_exp(value: float, kills: float, exp_per_kill: float) -> float:
    return value / (kills * exp_per_kill)


def raw_meter_value(setup: MeterSetup) -> dict[str, float]:
    """Return coins per meter EXP by item id, counting only the guaranteed drop."""
    prices = get_prices()
    return {drop.skyblock_id: drop_value(drop, prices) / drop.required_exp for drop in setup.drops()}


def estimated_value_if_selected_always(
    setup: MeterSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when the item stays selected."""
    prices = get_prices()
    exp = setup.exp_per_action
    result = {}
    for drop in setup.drops():
        kills = expected_kills(
            selected_survival_curve(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier)
        )
        result[drop.skyblock_id] = (coins_per_exp(drop_value(drop, prices), kills, exp), kills)
    return result


def estimated_value_if_selected_to(
    setup: MeterSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float, float]]:
    """Return (coins per EXP, expected kills, EXP at which to deselect) by item id."""
    prices = get_prices()
    exp = setup.exp_per_action
    result = {}
    for drop in setup.drops():
        best = search_deselect_point(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier)
        result[drop.skyblock_id] = (
            coins_per_exp(drop_value(drop, prices), best.expected_kills, exp),
            best.expected_kills,
            min(drop.required_exp, best.switch_kill * exp),
        )
    return result


def estimated_value_if_selected_from(
    setup: MeterSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when selected at the best moment."""
    prices = get_prices()
    exp = setup.exp_per_action
    result = {}
    for drop in setup.drops():
        best = search_activate_point(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier)
        kills = best.expected_kills
        result[drop.skyblock_id] = (coins_per_exp(drop_value(drop, prices), kills, exp), kills)
    return result
