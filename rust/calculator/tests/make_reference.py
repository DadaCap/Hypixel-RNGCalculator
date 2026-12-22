"""Writes reference.json, the results of the Python version that parity.rs checks against.

Run from the repository root with the Python package's dependencies: python rust/calculator/tests/make_reference.py
"""
# ruff: noqa: E402

import json
import sys
from pathlib import Path

HERE = Path(__file__).parent
sys.path.insert(0, str(HERE.parents[2] / "src"))

from slayer_rng import reports
from slayer_rng.core.catacombs import CatacombsSetup
from slayer_rng.core.experimentation import ExperimentationSetup
from slayer_rng.core.mining import CorpseSetup, NucleusSetup
from slayer_rng.core.models import SlayerType
from slayer_rng.core.setup import SLAYER_EXP_BY_TIER, SlayerSetup
from slayer_rng.data.catacombs import FLOOR_LOOT
from slayer_rng.data.magic_find import bonuses_for
from slayer_rng.data.mining import CORPSES
from slayer_rng.services import planner, prices, valuation

MAX_CHEST = {"treasure_accessory": 3, "boss_luck": 10, "catacombs_box": 10, "echo_of_boxes": 10, "echo_of_echoes": 10}
MAX_ROLLS = {"miners_blessing": 1, "high_roller": 1, "nucleic_veins": 100, "bigger_box": 10}


def fake_price(skyblock_id: str) -> float:
    """Any price will do, as long as it is different for each item."""
    return sum((index + 7) * ord(letter) ** 2 for index, letter in enumerate(skyblock_id)) * 137.25


class FakeTable(dict):
    def get(self, key, default=None):
        return fake_price(key)


def cases():
    """Yield (meter, options, setup)."""
    for slayer, tiers in SLAYER_EXP_BY_TIER.items():
        for tier in tiers:
            yield slayer.value, {"tier": tier}, SlayerSetup(slayer, tier)
            levels = {bonus.key: max(bonus.magic_find) for bonus in bonuses_for(slayer, tier)}
            options = {"highest_tier": max(tiers), "pity_level": 10, "base_magic_find": 187.5}
            yield (
                slayer.value,
                {"tier": tier, **options, **levels},
                SlayerSetup(slayer, tier, magic_find_bonuses=levels, **options),
            )
    capped = {"tier": 5, "base_magic_find": 499, "pathfinder": 1}
    yield "wolf", capped, SlayerSetup(SlayerType.WOLF, 5, 499, {"pathfinder": 1})
    for floor in FLOOR_LOOT:
        for options in ({}, {"score": 317, "pity_level": 7, **MAX_CHEST}, {"treasure_accessory": 1, "boss_luck": 3}):
            yield floor, options, CatacombsSetup(floor, **options)
        if floor not in ("f5", "f6", "f7", "m5", "m6"):
            yield floor, {"score": 281}, CatacombsSetup(floor, score=281)
    for options in ({}, MAX_ROLLS, {"bigger_box": 7, "echo_of_boxes": 3, "echo_of_echoes": 9, "pity_level": 4}):
        yield "nucleus", options, NucleusSetup(**options)
    for index, corpse in enumerate(CORPSES):
        for options in ({}, {"gifts_from_the_departed": 101, "milestone": 7}, {"milestone": 3, "pity_level": 10}):
            yield "corpses", {"corpse": index, **options}, CorpseSetup(corpse, **options)
    for options in ({}, {"guardian_pet": 1, "pity_level": 3}, {"guardian_pet": 1, "enderman_collection": 1}):
        yield "experimentation", {"enchanting_exp": 1_234_567, **options}, ExperimentationSetup(1_234_567, **options)


def result(meter, options, setup):
    bundle = prices.PriceBundle(FakeTable(), FakeTable())
    drops = setup.drops()
    budget = sum(drop.required_exp for drop in drops[:5]) * 1.5
    return {
        "meter": meter,
        "options": options,
        "exp_per_action": setup.exp_per_action,
        "final_magic_find": getattr(setup, "final_magic_find", None),
        "drops": [
            {
                "id": drop.skyblock_id,
                "name": drop.name,
                "market": drop.market_type,
                "required_exp": drop.required_exp,
                "amount": drop.amount,
                "cost": drop.cost,
                "price": prices.price_for(drop, bundle),
                "chances": [drop.chance(multiplier) for multiplier in (1, 1.3, 2, 2.6, 3)],
            }
            for drop in drops
        ],
        "table": reports.compare_meter_strategies(setup),
        "plan_budget": budget,
        "plan": [[s.name, s.start_exp, s.end_exp, s.guaranteed] for s in planner.build_selection_plan(setup, budget)],
    }


def main() -> None:
    bundle = prices.PriceBundle(FakeTable(), FakeTable())
    for module in (reports, valuation):
        module.get_prices = lambda: bundle
    prices.fetch_auction_price = lambda skyblock_id: fake_price(skyblock_id)
    results = [result(*case) for case in cases()]
    (HERE / "reference.json").write_text(json.dumps(results, indent=None), "utf-8", newline="\n")
    print(f"{len(results)} setups, {sum(len(r['drops']) for r in results)} drops")


if __name__ == "__main__":
    main()
