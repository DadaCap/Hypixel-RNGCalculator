"""Coin value of selecting each item on the RNG meter."""

from ..core.models import MeterDrop
from ..core.setup import MeterSetup
from ..core.strategy import best_meter_use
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
    """Return (coins per EXP, average kills per drop) by item id when the item stays selected."""
    prices = get_prices()
    exp = setup.exp_per_action
    result = {}
    for drop in setup.drops():
        use = best_meter_use(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier, always_selected=True)
        cpe = coins_per_exp(drop_value(drop, prices), use.kills_per_drop, exp)
        result[drop.skyblock_id] = (cpe, use.kills_per_drop)
    return result


def estimated_value_if_selected_to(
    setup: MeterSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float, float]]:
    """Return (coins per EXP, average kills per drop, EXP at which to deselect) by item id.

    The item is selected again when the meter is full.
    """
    prices = get_prices()
    exp = setup.exp_per_action
    result = {}
    for drop in setup.drops():
        use = best_meter_use(drop.chance, drop.required_exp, exp, base_multiplier, max_multiplier)
        cpe = coins_per_exp(drop_value(drop, prices), use.kills_per_drop, exp)
        result[drop.skyblock_id] = (cpe, use.kills_per_drop, use.deselect_exp)
    return result
