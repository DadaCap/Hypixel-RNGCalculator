"""Coin value of selecting each item on the RNG meter."""

from ..core.probability import expected_kills, magic_find_chance, selected_survival_curve
from ..core.setup import SlayerSetup
from ..core.strategy import search_activate_point, search_deselect_point
from ..data.items import items_for_tier
from .prices import get_prices, price_for


def coins_per_exp(value: float, kills: float, exp_per_kill: float) -> float:
    return value / (kills * exp_per_kill)


def raw_meter_value(setup: SlayerSetup) -> dict[str, float]:
    """Return coins per meter EXP by item id, counting only the guaranteed drop."""
    prices = get_prices()
    return {
        item.skyblock_id: item.amount(setup.tier) * price_for(item, prices) / item.required_exp(setup.completed_tier)
        for item in items_for_tier(setup.slayer, setup.tier)
    }


def estimated_value_if_selected_always(
    setup: SlayerSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when the item stays selected."""
    prices = get_prices()
    result = {}
    for item in items_for_tier(setup.slayer, setup.tier):
        chance = magic_find_chance(item.base_chance(setup.tier), setup.total_magic_find)
        required_exp = item.required_exp(setup.completed_tier)
        kills = expected_kills(
            selected_survival_curve(chance, required_exp, setup.exp_per_kill, base_multiplier, max_multiplier)
        )
        value = item.amount(setup.tier) * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, setup.exp_per_kill), kills)
    return result


def estimated_value_if_selected_to(
    setup: SlayerSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float, float]]:
    """Return (coins per EXP, expected kills, EXP at which to deselect) by item id."""
    prices = get_prices()
    result = {}
    for item in items_for_tier(setup.slayer, setup.tier):
        chance = magic_find_chance(item.base_chance(setup.tier), setup.total_magic_find)
        required_exp = item.required_exp(setup.completed_tier)
        best = search_deselect_point(chance, required_exp, setup.exp_per_kill, base_multiplier, max_multiplier)
        value = item.amount(setup.tier) * price_for(item, prices)
        result[item.skyblock_id] = (
            coins_per_exp(value, best.expected_kills, setup.exp_per_kill),
            best.expected_kills,
            min(required_exp, best.switch_kill * setup.exp_per_kill),
        )
    return result


def estimated_value_if_selected_from(
    setup: SlayerSetup, base_multiplier: float = 1.0, max_multiplier: float = 3.0
) -> dict[str, tuple[float, float]]:
    """Return (coins per EXP, expected kills) by item id when selected at the best moment."""
    prices = get_prices()
    result = {}
    for item in items_for_tier(setup.slayer, setup.tier):
        chance = magic_find_chance(item.base_chance(setup.tier), setup.total_magic_find)
        required_exp = item.required_exp(setup.completed_tier)
        kills = search_activate_point(
            chance, required_exp, setup.exp_per_kill, base_multiplier, max_multiplier
        ).expected_kills
        value = item.amount(setup.tier) * price_for(item, prices)
        result[item.skyblock_id] = (coins_per_exp(value, kills, setup.exp_per_kill), kills)
    return result
