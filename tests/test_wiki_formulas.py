"""Checks against https://hypixelskyblock.minecraft.wiki/w/RNG_Meters and the boss pages (0.27.3)."""

import pytest

from slayer_rng.core.probability import magic_find_chance, proportional_chance, selected_drop_chance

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
    assert {i.skyblock_id: i.required_exp(5) for i in items} == WIKI_REQUIRED_EXP[slayer_name]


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
    base = proportional_chance(magic_find_chance(0.01, magic_find))
    chance = selected_drop_chance(fill, base, 1.0, 3.0)
    assert chance == pytest.approx(expected, rel=1e-5)


def make_setup(slayer, slayer_name="WOLF", tier=5, **options):
    return slayer.SlayerSetup(slayer.SlayerType[slayer_name], tier, **options)


def test_tier_is_required(slayer):
    with pytest.raises(TypeError, match="tier"):
        slayer.SlayerSetup(slayer.SlayerType.WOLF)


@pytest.mark.parametrize(
    ("tier", "pity_level", "exp"), [(3, 0, 100), (4, 0, 500), (5, 0, 1_500), (4, 10, 550), (5, 10, 1_650)]
)
def test_exp_per_action_from_tier_and_pity(slayer, tier, pity_level, exp):
    assert make_setup(slayer, tier=tier, pity_level=pity_level).exp_per_action == exp


@pytest.mark.parametrize(
    ("slayer_name", "tier", "bonuses", "magic_find"),
    [
        ("SPIDER", 5, {}, 100),
        ("SPIDER", 5, {"slayer_level": 8}, 108),
        ("SPIDER", 5, {"slayer_level": 9}, 110),
        ("SPIDER", 5, {"habanero_tactics": 4}, 104),
        ("SPIDER", 5, {"wolf_fur_mixin": 1}, 105),
        ("SPIDER", 5, {"pathfinder": 1}, 120),
        ("SPIDER", 5, {"shuriken": 1}, 105),
        ("SPIDER", 3, {"shriveled_bracelet": 1, "arthropod_fortune": 9, "spider_eye_soup": 1}, 110.5),
        ("WOLF", 4, {"animal_fortune": 10, "animal_accessory": 4, "frogspawn_chowder": 1}, 110),
        ("WOLF", 5, {"arcane_fortune": 1, "spellweavers_soup": 1}, 101.5),
    ],
)
def test_final_magic_find(slayer, slayer_name, tier, bonuses, magic_find):
    setup = make_setup(slayer, slayer_name, tier, base_magic_find=100, magic_find_bonuses=bonuses)
    assert setup.final_magic_find == magic_find


def test_final_magic_find_is_capped(slayer):
    assert make_setup(slayer, base_magic_find=495, magic_find_bonuses={"pathfinder": 1}).final_magic_find == 500


@pytest.mark.parametrize(("tier", "highest_tier", "exp"), [(4, None, 500_000), (4, 5, 250_000), (5, None, 250_000)])
def test_paragon_required_exp_depends_on_completed_tier(slayer, tier, highest_tier, exp):
    setup = make_setup(slayer, tier=tier, highest_tier=highest_tier)
    assert find(slayer, "WOLF", "SHARD_PARAGON").required_exp(setup.completed_tier) == exp


@pytest.mark.parametrize(
    "bonus", [{"base_magic_find": 200}, {"pity_level": 10}, {"magic_find_bonuses": {"slayer_level": 9}}]
)
def test_every_bonus_speeds_up_every_drop(slayer, bonus):
    base = slayer.estimated_value_if_selected_always(make_setup(slayer))
    boosted = slayer.estimated_value_if_selected_always(make_setup(slayer, **bonus))
    assert all(boosted[item][1] < base[item][1] for item in base)


def test_items_above_the_tier_are_left_out(slayer):
    tier4 = make_setup(slayer, "SPIDER", 4)
    assert "PRIMORDIAL_EYE" in slayer.raw_meter_value(make_setup(slayer, "SPIDER", 5))
    assert "PRIMORDIAL_EYE" not in slayer.raw_meter_value(tier4)
    assert "Primordial Eye" not in slayer.compare_meter_strategies(tier4)
    assert all(step.skyblock_id != "PRIMORDIAL_EYE" for step in slayer.build_selection_plan(tier4, 10**9))


@pytest.mark.parametrize(
    "options",
    [
        {"tier": 2},
        {"tier": 6},
        {"base_magic_find": -1},
        {"base_magic_find": float("nan")},
        {"base_magic_find": 501},
        {"pity_level": -1},
        {"pity_level": 11},
        {"magic_find_bonuses": {"animal_fortune": 11}},
        {"magic_find_bonuses": {"habanero_tactics": 3}},
        {"magic_find_bonuses": {"shriveled_bracelet": 1}},
        {"tier": 4, "magic_find_bonuses": {"arcane_fortune": 1}},
        {"magic_find_bonuses": {"unknown": 1}},
        {"tier": 4, "highest_tier": 3},
        {"highest_tier": 6},
    ],
)
def test_invalid_setups_are_rejected(slayer, options):
    with pytest.raises(ValueError, match="must be"):
        make_setup(slayer, **options)


def test_plan_follows_value_order(slayer):
    setup = make_setup(slayer, "SPIDER")
    values = slayer.raw_meter_value(setup)
    plan = slayer.build_selection_plan(setup, sum(WIKI_REQUIRED_EXP["SPIDER"].values()))
    assert [step.skyblock_id for step in plan] == sorted(values, key=values.get, reverse=True)
