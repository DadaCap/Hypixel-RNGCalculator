"""Checks of the meters beyond Spider and Wolf against the wiki (December 2026)."""

import pytest
from test_characterization_prices import bundle
from test_characterization_strategies import answer_prompts, run_main

from slayer_rng.core.catacombs import _chances_with_multiplier
from slayer_rng.core.setup import boosted_box_level
from slayer_rng.data.catacombs import CHEST_ITEM_IDS, FLOOR_LOOT

MAX_CHEST_BONUSES = {
    "treasure_accessory": 3,
    "boss_luck": 10,
    "catacombs_box": 10,
    "echo_of_boxes": 10,
    "echo_of_echoes": 10,
}


def slayer_setup(slayer, name, tier, **options):
    return slayer.SlayerSetup(slayer.SlayerType[name], tier, **options)


def every_setup(slayer):
    tiers = {"ZOMBIE": 5, "SPIDER": 5, "WOLF": 5, "ENDERMAN": 4, "BLAZE": 4, "VAMPIRE": 5}
    return {
        **{name: slayer_setup(slayer, name, tier) for name, tier in tiers.items()},
        **{floor: slayer.CatacombsSetup(floor) for floor in FLOOR_LOOT},
        "nucleus": slayer.NucleusSetup(),
        **{corpse: slayer.CorpseSetup(corpse) for corpse in ("lapis", "tungsten", "umber", "vanguard")},
        "experimentation": slayer.ExperimentationSetup(1_000_000),
    }


def find(setup, name):
    return next(drop for drop in setup.drops() if drop.name == name)


def required(setup):
    return {drop.skyblock_id: drop.required_exp for drop in setup.drops()}


def test_every_meter_gives_usable_drops(slayer):
    setups = every_setup(slayer)
    assert len(setups) == 6 + 14 + 1 + 4 + 1
    for name, setup in setups.items():
        drops = setup.drops()
        assert len({drop.skyblock_id for drop in drops}) == len({drop.name for drop in drops}) == len(drops), name
        for drop in drops:
            chances = [drop.chance(1 + step / 4) for step in range(9)]
            assert 0 < chances[0] < 1, (name, drop.name)
            assert chances == sorted(chances), (name, drop.name)
            assert drop.required_exp > 0, (name, drop.name)


@pytest.mark.parametrize(
    ("name", "header"),
    [("VAMPIRE", "CPB"), ("f1", "CPR"), ("nucleus", "CPB"), ("umber", "CPC"), ("experimentation", "CPG")],
)
def test_tables_cover_every_drop(slayer, name, header):
    setup = every_setup(slayer)[name]
    table = slayer.compare_meter_strategies(setup)
    assert header in table.splitlines()[1]
    assert all(drop.name in table for drop in setup.drops())
    assert slayer.build_selection_plan(setup, 10**6)


def test_best_item_is_the_one_the_meter_helps_most(slayer, network):
    """Hot Potato Book sells for more per run, but mostly from drops that need no meter."""
    network.sold = []
    network.skyhelper = {}
    prices = {"HOT_POTATO_BOOK": 1_000_000, "IMPLOSION_SCROLL": 98_000_000}
    network.bazaar = {"products": {i: {"quick_status": {"sellPrice": p}} for i, p in prices.items()}}
    setup = slayer.CatacombsSetup("f7")
    rows = {
        cells[0]: cells[1:]
        for line in slayer.compare_meter_strategies(setup).splitlines()
        if len(cells := [cell.strip() for cell in line.strip("|").split("|")]) == 5
    }
    total, gain = (
        {name: float(rows[name][i].replace(",", "")) for name in rows if name not in ("Item", "BEST")} for i in (1, 2)
    )
    assert max(total, key=total.get) == "Hot Potato Book"
    assert max(gain, key=gain.get) == "Implosion"
    assert rows["BEST"][-1] == ": Implosion"
    value = 50_000_000
    kills = slayer.estimated_value_if_selected_always(setup)["IMPLOSION_SCROLL"][1]
    assert gain["Implosion"] == pytest.approx(value / kills - value * find(setup, "Implosion").chance(1), abs=0.01)


@pytest.mark.parametrize(
    ("name", "tier", "exp", "expected"),
    [
        ("ZOMBIE", 5, 1_500, {"SCYTHE_BLADE": 250_000, "SEVERED_HAND": 666_666, "DYE_MATCHA": 25_000_000}),
        ("ENDERMAN", 4, 500, {"SHARD_PARAGON": 500_000, "JUDGEMENT_CORE": 666_666, "NULL_ATOM": 10_000}),
        ("BLAZE", 4, 500, {"DYE_FLAME": 25_000_000, "SUBZERO_INVERTER": 500_000}),
        (
            "VAMPIRE",
            5,
            150,
            {
                "DYE_SANGRIA": 500_000,
                "ENCHANTED_BOOK_BUNDLE_QUANTUM": 2_250,
                "BUBBA_BLISTER": 3_000,
                "GUARDIAN_LUCKY_BLOCK": 4_500,
                "MCGRUBBER_BURGER": 9_000,
                "UNFANGED_VAMPIRE_PART": 22_500,
                "ENCHANTED_BOOK_BUNDLE_THE_ONE": 12_857,
            },
        ),
    ],
)
def test_new_slayers_match_the_wiki(slayer, name, tier, exp, expected):
    setup = slayer_setup(slayer, name, tier)
    assert setup.exp_per_action == exp
    assert required(setup).items() >= expected.items()


@pytest.mark.parametrize("name", ["ENDERMAN", "BLAZE"])
def test_bosses_without_tier_5(slayer, name):
    with pytest.raises(ValueError, match="tier must be one of"):
        slayer_setup(slayer, name, 5)
    with pytest.raises(ValueError, match="between the tier and 4"):
        slayer_setup(slayer, name, 4, highest_tier=5)


@pytest.mark.parametrize(
    ("name", "tier", "bonuses", "magic_find"),
    [
        ("ZOMBIE", 5, {"undead_fortune": 10, "mayfly_stew": 1, "slayer_level": 9}, 16),
        ("ENDERMAN", 4, {"void_porridge": 1, "pathfinder": 1}, 21),
        ("BLAZE", 4, {"flaming_hot_chilli": 1, "wolf_fur_mixin": 1}, 6),
        ("VAMPIRE", 5, {"slayer_level": 4}, 4),
        ("VAMPIRE", 5, {"slayer_level": 5, "shuriken": 1}, 11),
    ],
)
def test_magic_find_of_new_slayers(slayer, name, tier, bonuses, magic_find):
    assert slayer_setup(slayer, name, tier, magic_find_bonuses=bonuses).final_magic_find == magic_find


def test_bonuses_that_do_not_work_in_the_rift(slayer):
    for bonus in ({"pathfinder": 1}, {"habanero_tactics": 5}, {"slayer_level": 6}):
        with pytest.raises(ValueError, match="must be"):
            slayer_setup(slayer, "VAMPIRE", 5, magic_find_bonuses=bonus)


@pytest.mark.parametrize(
    ("floor", "bonuses", "name", "percent"),
    [
        ("f5", {}, "Shadow Assassin Cloak", 2.0203),
        ("f5", MAX_CHEST_BONUSES, "Last Breath", 0.4004),
        ("f7", {}, "Necron's Handle", 0.1067),
        ("f7", {}, "Recombobulator 3000", 4.4179),
        ("f7", MAX_CHEST_BONUSES, "Necron's Handle", 0.1176),
        ("f7", MAX_CHEST_BONUSES, "Implosion", 0.2041),
        ("f7", MAX_CHEST_BONUSES, "Wither Catalyst", 7.9833),
        ("m5", MAX_CHEST_BONUSES, "Third Master Star", 1.1678),
        ("m5", {}, "Livid Dye", 0.02),
        ("m7", MAX_CHEST_BONUSES, "Dark Claymore", 0.1181),
        ("m7", {"score": 280}, "Dark Claymore", 0.072),
    ],
)
def test_chest_chances_match_the_wiki(slayer, floor, bonuses, name, percent):
    drop = find(slayer.CatacombsSetup(floor, **bonuses), name)
    assert drop.chance(1) * 100 == pytest.approx(percent, rel=0.02)


def test_selected_chest_chance_between_whole_multipliers(slayer):
    setup = slayer.CatacombsSetup("f7")
    index = next(i for i, entry in enumerate(FLOOR_LOOT["f7"]) if entry.name == "Precursor Gear")
    exact = _chances_with_multiplier("f7", setup.chest_quality, index, 2.5)[index]
    assert find(setup, "Precursor Gear").chance(2.5) == pytest.approx(exact, rel=0.005)


@pytest.mark.parametrize(
    ("floor", "options", "exp"),
    [("f7", {}, 300), ("f7", {"score": 317, "pity_level": 10}, 348.7), ("f1", {"score": 280}, 196)],
)
def test_dungeon_score_fills_the_meter(slayer, floor, options, exp):
    assert slayer.CatacombsSetup(floor, **options).exp_per_action == pytest.approx(exp)


def test_required_dungeon_score(slayer):
    assert required(slayer.CatacombsSetup("f7"))["NECRON_HANDLE"] == 281_120
    assert required(slayer.CatacombsSetup("m7"))["NECRON_HANDLE"] == 231_566
    assert "SHARD_WITHER" not in required(slayer.CatacombsSetup("f7"))


def test_every_chest_item_has_an_id():
    assert {entry.name for loot in FLOOR_LOOT.values() for entry in loot} == set(CHEST_ITEM_IDS)


def test_chest_cost_is_deducted(slayer, network):
    network.sold = None
    network.skyhelper = {}
    network.bazaar = {"products": {"IMPLOSION_SCROLL": {"quick_status": {"sellPrice": 48_210_840.0}}}}
    values = slayer.raw_meter_value(slayer.CatacombsSetup("f7"))
    assert values["IMPLOSION_SCROLL"] == 1.0
    # Worth less than its 98,000,000 chest cost: left unclaimed, not a loss.
    assert values["NECRON_HANDLE"] == 0


def test_box_attribute_boost():
    assert boosted_box_level(10, 10, 10) == pytest.approx(13)
    assert boosted_box_level(10, 0, 10) == 10


def test_nucleus(slayer):
    maxed = {"miners_blessing": 1, "high_roller": 1, "nucleic_veins": 100, "bigger_box": 10}
    setup = slayer.NucleusSetup(**maxed, echo_of_boxes=10, echo_of_echoes=10)
    assert setup.average_rolls == pytest.approx(20.65)
    assert setup.exp_per_action == 1_000
    # The wiki lists rolls x chance, which is close for rare items.
    assert find(setup, "Divan's Alloy").chance(1) * 100 == pytest.approx(0.11427, rel=0.001)
    assert find(slayer.NucleusSetup(), "Jade Dye").chance(1) * 100 == pytest.approx(0.017, rel=0.001)


@pytest.mark.parametrize(
    ("corpse", "exp", "rolls", "name", "roll_percent"),
    [
        ("lapis", 500, 4.902, "Umber Key", 0.149254),
        ("tungsten", 2_500, 5.902, "Caged Wisp", 0.03012),
        ("umber", 2_500, 5.902, "Frostbitten Dye", 0.004),
        ("vanguard", 25_000, 6.902, "Shattered Locket", 0.142248),
    ],
)
def test_corpses(slayer, corpse, exp, rolls, name, roll_percent):
    setup = slayer.CorpseSetup(corpse, gifts_from_the_departed=101, milestone=6)
    assert setup.exp_per_action == exp
    assert setup.average_rolls == pytest.approx(rolls)
    assert find(setup, name).chance(1) == pytest.approx(1 - (1 - roll_percent / 100) ** rolls, rel=1e-3)


def test_corpse_stacks_are_averaged(slayer):
    assert find(slayer.CorpseSetup("vanguard"), "Umber Key").amount == pytest.approx(240 / 140)


def test_experimentation(slayer):
    setup = slayer.ExperimentationSetup(1_500_000, pity_level=10, guardian_pet=1, enderman_collection=1)
    assert setup.exp_per_action == pytest.approx(1_650)
    assert find(setup, "Enchanted Book (Power VII)").chance(1) * 100 == pytest.approx(0.027 * 1.22)
    assert find(setup, "Enchanted Book (Power VI)").chance(3) * 100 == pytest.approx(5.618 * 3)


@pytest.mark.parametrize(
    ("class_name", "options"),
    [
        ("CatacombsSetup", {"floor": "f8"}),
        ("CatacombsSetup", {"floor": "f1", "score": 269}),
        ("CatacombsSetup", {"floor": "f6", "score": 299}),
        ("CatacombsSetup", {"floor": "f1", "boss_luck": 2}),
        ("CorpseSetup", {"corpse": "steve"}),
        ("CorpseSetup", {"corpse": "lapis", "pity_level": 11}),
        ("NucleusSetup", {"nucleic_veins": 101}),
        ("ExperimentationSetup", {"enchanting_exp": 1_000}),
        ("ExperimentationSetup", {"enchanting_exp": float("nan")}),
    ],
)
def test_invalid_options_are_rejected(slayer, class_name, options):
    with pytest.raises(ValueError, match="must be"):
        getattr(slayer, class_name)(**options)


def test_markets_that_skip_coflnet(slayer, network):
    prices = bundle(slayer)
    prices.skyhelper["LVL_1_LEGENDARY_SPIRIT"] = prices.skyhelper["JASPER_CRYSTAL"] = 5
    assert slayer.price_for(find(slayer.CatacombsSetup("f4"), "Spirit Pet"), prices) == 5
    assert slayer.price_for(find(slayer.NucleusSetup(), "Jasper Crystal"), prices) == 0
    assert not network.requests


SCRIPT_CASES = [
    (
        "m4 --score 280 --treasure-accessory 3 --boss-luck 5 --catacombs-box 4 --echo-of-boxes 2 --pity-level 1",
        ["m4", "280", "3", "5", "4", "2", "", "1"],
        lambda s: s.CatacombsSetup(
            "m4", 280, treasure_accessory=3, boss_luck=5, catacombs_box=4, echo_of_boxes=2, pity_level=1
        ),
    ),
    (
        "nucleus --miners-blessing --nucleic-veins 50",
        ["nucleus", "y", "", "50", "", "", "", ""],
        lambda s: s.NucleusSetup(miners_blessing=1, nucleic_veins=50),
    ),
    (
        "corpses --corpse vanguard --milestone 3",
        ["corpses", "", "Vanguard", "", "3", ""],
        lambda s: s.CorpseSetup("vanguard", milestone=3),
    ),
    (
        "experimentation --enchanting-exp 900000 --guardian-pet",
        ["Experimentation", "900", "abc", "900000", "maybe", "y", "n", ""],
        lambda s: s.ExperimentationSetup(900_000, guardian_pet=1),
    ),
]


@pytest.mark.parametrize(("arguments", "answers", "build"), SCRIPT_CASES, ids=lambda case: str(case)[:15])
def test_main_script_gives_the_same_table_with_arguments_and_prompts(
    slayer, monkeypatch, capsys, arguments, answers, build
):
    expected = slayer.compare_meter_strategies(build(slayer)) + "\n"
    run_main(monkeypatch, *arguments.split())
    assert capsys.readouterr().out == expected
    questions = answer_prompts(monkeypatch, *answers)
    run_main(monkeypatch)
    assert len(questions) == len(answers)
    assert capsys.readouterr().out.endswith(expected)


def test_main_script_vampire(slayer, monkeypatch, capsys):
    run_main(monkeypatch, "vampire", "--tier", "5", "--slayer-level", "5")
    assert capsys.readouterr().out.startswith("Final Magic Find: 6\n")


@pytest.mark.parametrize(
    ("arguments", "message"),
    [
        (["corpses"], "required: --corpse"),
        (["f6", "--score", "290"], "score must be at least 300"),
        (["f8"], "invalid choice"),
        (["vampire", "--tier", "5", "--pathfinder"], "unrecognized arguments"),
    ],
)
def test_main_script_rejects_bad_meter_arguments(slayer, monkeypatch, capsys, arguments, message):
    with pytest.raises(SystemExit):
        run_main(monkeypatch, *arguments)
    assert message in capsys.readouterr().err
