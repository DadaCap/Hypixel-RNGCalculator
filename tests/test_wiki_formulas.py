"""Checks against https://hypixelskyblock.minecraft.wiki/w/RNG_Meters and the boss pages (0.27.3)."""

import pytest

from slayer_rng.core.probability import magic_find_chance, selected_drop_chance

WIKI_REQUIRED_EXP = {
    "SPIDER": {
        "DYE_BRICK_RED": 25_000_000,
        "TOXIC_ARROW_POISON": 10_000,
        "RUNE_BITE;1": 200_000,
        "RUNE_DARKNESS_WITHIN;1": 200_000,
        "SHARD_PRIMORDIAL": 50_000,
        "SPIDER_CATALYST": 50_000,
        "ENCHANTMENT_BANE_OF_ARTHROPODS;6": 200_000,
        "TARANTULA_CATALYST": 100_000,
        "FLY_SWATTER": 200_000,
        "SHARD_PARAGON": 250_000,
        "VIAL_OF_VENOM": 500_000,
        "TARANTULA_TALISMAN": 200_000,
        "DIGESTED_MOSQUITO": 500_000,
        "TARANTULA_SILK": 10_000,
        "SHRIVELED_WASP": 250_000,
        "ENSNARED_SNAIL": 666_666,
        "PRIMORDIAL_EYE": 2_500_000,
    },
    "WOLF": {
        "HAMSTER_WHEEL": 10_000,
        "RUNE_SPIRIT;1": 200_000,
        "ENCHANTMENT_CRITICAL;6": 200_000,
        "FURBALL": 50_000,
        "RED_CLAW_EGG": 250_000,
        "SHARD_PARAGON": 250_000,
        "RUNE_COUTURE;1": 333_333,
        "OVERFLUX_CAPACITOR": 500_000,
        "GRIZZLY_BAIT": 500_000,
        "DYE_CELESTE": 25_000_000,
    },
}


def find(slayer, slayer_name, skyblock_id):
    return next(i for i in slayer.ITEM_DATA[slayer.SlayerType[slayer_name]] if i.skyblock_id == skyblock_id)


@pytest.mark.parametrize("slayer_name", WIKI_REQUIRED_EXP)
def test_required_exp_matches_the_wiki(slayer, slayer_name):
    items = slayer.ITEM_DATA[slayer.SlayerType[slayer_name]]
    assert {i.skyblock_id: i.required_exp for i in items} == WIKI_REQUIRED_EXP[slayer_name]


@pytest.mark.parametrize(("slayer_name", "dye"), [("SPIDER", "DYE_BRICK_RED"), ("WOLF", "DYE_CELESTE")])
def test_dye_chance_rises_with_tier(slayer, slayer_name, dye):
    item = find(slayer, slayer_name, dye)
    percents = [item.base_chance(tier) * 100 for tier in (1, 2, 3, 4, 5)]
    assert percents == pytest.approx([0.00004, 0.0001, 0.0002, 0.0004, 0.001])


def test_paragon_chance_by_tier(slayer):
    item = find(slayer, "WOLF", "SHARD_PARAGON")
    assert [item.base_chance(tier) for tier in (3, 4, 5)] == pytest.approx([0, 0.001, 0.002])


@pytest.mark.parametrize(
    ("slayer_name", "skyblock_id", "amounts"),
    [("SPIDER", "TOXIC_ARROW_POISON", [8, 16, 32, 64]), ("WOLF", "HAMSTER_WHEEL", [1, 2, 3, 4])],
)
def test_amount_by_tier(slayer, slayer_name, skyblock_id, amounts):
    item = find(slayer, slayer_name, skyblock_id)
    assert [item.amount(tier) for tier in (2, 3, 4, 5)] == amounts


@pytest.mark.parametrize(
    ("fill", "magic_find", "expected"),
    [(0, 0, 0.01), (0, 200, 0.03), (0.25, 0, 0.015), (0.5, 100, 0.04), (0.999999, 0, 0.03), (1, 0, 1), (0.5, 1e6, 1)],
)
def test_selected_chance_with_magic_find(fill, magic_find, expected):
    chance = selected_drop_chance(fill, magic_find_chance(0.01, magic_find), 1.0, 3.0)
    assert chance == pytest.approx(expected, rel=1e-5)


def test_magic_find_defaults_to_zero_and_speeds_up_drops(slayer):
    always, wolf = slayer.estimated_value_if_selected_always, slayer.SlayerType.WOLF
    assert always(wolf) == always(wolf, magic_find=0)
    lucky, normal = always(wolf, magic_find=200), always(wolf)
    assert all(lucky[item][1] < normal[item][1] for item in normal)


def test_tier_defaults_to_five_with_its_slayer_exp(slayer):
    always, wolf = slayer.estimated_value_if_selected_always, slayer.SlayerType.WOLF
    assert always(wolf) == always(wolf, 1_500, tier=5)
    assert always(wolf, tier=4) == always(wolf, 500, tier=4)
    assert slayer.estimated_value_if_selected_to(wolf) == slayer.estimated_value_if_selected_to(wolf, 5)


def test_items_above_the_tier_are_left_out(slayer):
    spider = slayer.SlayerType.SPIDER
    assert "PRIMORDIAL_EYE" in slayer.raw_meter_value(spider)
    assert "PRIMORDIAL_EYE" not in slayer.raw_meter_value(spider, tier=4)
    assert "Primordial Eye" not in slayer.compare_meter_strategies(spider, tier=4)
    assert all(step.skyblock_id != "PRIMORDIAL_EYE" for step in slayer.build_selection_plan(spider, 10**9, tier=4))


@pytest.mark.parametrize("tier", [0, 2, 6])
def test_tiers_that_do_not_fill_the_meter_are_rejected(slayer, tier):
    with pytest.raises(ValueError, match="tier must be between 3 and 5"):
        slayer.raw_meter_value(slayer.SlayerType.WOLF, tier)


def test_plan_follows_value_order(slayer):
    spider = slayer.SlayerType.SPIDER
    values = slayer.raw_meter_value(spider)
    plan = slayer.build_selection_plan(spider, sum(WIKI_REQUIRED_EXP["SPIDER"].values()))
    assert [step.skyblock_id for step in plan] == sorted(values, key=values.get, reverse=True)


@pytest.mark.parametrize("slayer_name", ["SPIDER", "WOLF"])
def test_tier_and_magic_find_reach_every_calculation(slayer, golden, slayer_name):
    boss = slayer.SlayerType[slayer_name]
    options = {"tier": 4, "magic_find": 200}
    golden(f"tier4/raw/{slayer_name}", slayer.raw_meter_value(boss, tier=4))
    golden(f"tier4-mf200/always/{slayer_name}", slayer.estimated_value_if_selected_always(boss, **options))
    golden(f"tier4-mf200/to/{slayer_name}", slayer.estimated_value_if_selected_to(boss, **options))
    golden(f"tier4-mf200/from/{slayer_name}", slayer.estimated_value_if_selected_from(boss, **options))
    golden(f"tier4-mf200/compare/{slayer_name}", slayer.compare_meter_strategies(boss, **options))


@pytest.mark.parametrize("magic_find", [-1, float("nan")])
def test_invalid_magic_find_is_rejected(magic_find):
    with pytest.raises(ValueError, match="magic_find must be 0 or more"):
        magic_find_chance(0.01, magic_find)


def test_zero_exp_per_kill_is_not_replaced_by_the_default(slayer):
    with pytest.raises(ZeroDivisionError):
        slayer.compare_meter_strategies(slayer.SlayerType.WOLF, 0)
