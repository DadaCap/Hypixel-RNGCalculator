"""Coin value of selecting each item on the RNG meter."""

from ..core.models import SlayerType
from ..core.probability import expected_kills, selected_survival_curve
from ..core.strategy import search_activate_point, search_deselect_point
from ..data.items import ITEM_DATA
from .prices import get_prices, price_for


def coins_per_exp(value: float, kills: float, exp_per_kill: float) -> float:
    exp = kills * exp_per_kill
    return value / exp if exp > 0 else 0.0


def raw_meter_value(slayer: SlayerType) -> dict[str, float]:
    """Return coins per meter EXP by item id, counting only the guaranteed drop."""
    prices = get_prices()
    return {item.skyblock_id: item.amount * price_for(item, prices) / item.required_exp for item in ITEM_DATA[slayer]}


def estimated_value_if_selected_always(
    slayer: SlayerType, exp_per_kill: float = 500, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when the item stays selected."""
    prices = get_prices()
    result = {}
    for item in ITEM_DATA[slayer]:
        kills = expected_kills(
            selected_survival_curve(item.base_chance, item.required_exp, exp_per_kill, base_multiplier, max_multiplier)
        )
        value = item.amount * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, exp_per_kill), kills)
    return result


def estimated_value_if_selected_to(
    slayer: SlayerType, tier: int, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float, float]]:
    """Return (coins per EXP, expected kills, EXP at which to deselect) by item id."""
    exp_per_kill = 500
    prices = get_prices()
    result = {}
    for item in ITEM_DATA[slayer]:
        best = search_deselect_point(item, exp_per_kill, base_multiplier, max_multiplier)
        value = item.amount_by_tier.get(tier, item.amount) * price_for(item, prices)
        result[item.skyblock_id] = (
            coins_per_exp(value, best.expected_kills, exp_per_kill),
            best.expected_kills,
            min(item.required_exp, best.switch_kill * exp_per_kill),
        )
    return result


def estimated_value_if_selected_from(
    slayer: SlayerType, exp_per_kill: float = 500, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when selected at the best moment."""
    prices = get_prices()
    result = {}
    for item in ITEM_DATA[slayer]:
        kills = search_activate_point(item, exp_per_kill, base_multiplier, max_multiplier).expected_kills
        value = item.amount * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, exp_per_kill), kills)
    return result
