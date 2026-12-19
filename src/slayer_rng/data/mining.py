"""Loot of the Crystal Nucleus Bundle and of Frozen Corpses, from the wiki (December 2026)."""

from typing import NamedTuple


class MeterItem(NamedTuple):
    skyblock_id: str
    market_type: str
    required_exp: int


NUCLEUS_TOTAL_WEIGHT = 307_212
# Name: (item, weight).
NUCLEUS_LOOT = {
    "Pickonimbus 2000": (MeterItem("PICKONIMBUS", "auction", 4_000), 10_000),
    "Prehistoric Egg": (MeterItem("PREHISTORIC_EGG", "auction", 8_000), 5_000),
    "Divan Fragment": (MeterItem("DIVAN_FRAGMENT", "bazaar", 8_000), 6_000),
    "Ruby Crystal": (MeterItem("RUBY_CRYSTAL", "untradeable", 8_000), 2_500),
    "Jasper Crystal": (MeterItem("JASPER_CRYSTAL", "untradeable", 10_000), 2_500),
    "Helix Fossil": (MeterItem("HELIX", "bazaar", 10_000), 4_000),
    "Enchanted Book (Lapidary I)": (MeterItem("ENCHANTMENT_LAPIDARY;1", "bazaar", 10_000), 4_000),
    "Dwarven O's Gemstone Grahams": (MeterItem("DWARVEN_OS_GEMSTONE_GRAHAMS", "bazaar", 20_000), 1_450),
    "Jaderald": (MeterItem("JADERALD", "bazaar", 20_000), 1_450),
    "Enchanted Book (Fortune IV)": (MeterItem("ENCHANTMENT_FORTUNE;4", "bazaar", 35_000), 700),
    "Gemstone Mixture": (MeterItem("GEMSTONE_MIXTURE", "bazaar", 35_000), 700),
    # 35,000 in the wiki's table, 50,000 in its copy of the menu, which fits the weight.
    "Precious Pearl": (MeterItem("PRECIOUS_PEARL", "bazaar", 50_000), 500),
    "Claw Fossil": (MeterItem("CLAW_FOSSIL", "bazaar", 50_000), 500),
    "Recall Potion": (MeterItem("RECALL_POTION", "auction", 100_000), 250),
    "Quick Claw": (MeterItem("PET_ITEM_QUICK_CLAW", "auction", 450_000), 50),
    "Divan's Alloy": (MeterItem("DIVAN_ALLOY", "auction", 1_000_000), 17),
}
JADE_DYE = MeterItem("DYE_JADE", "auction", 2_500_000)
JADE_DYE_ROLL_CHANCE = 0.00001

CORPSE_ITEMS = {
    "Dead Man's Chestplate": MeterItem("DEAD_MANS_CHESTPLATE", "auction", 12_000),
    "Flawless Onyx Gemstone": MeterItem("FLAWLESS_ONYX_GEM", "bazaar", 60_000),
    "Flawless Citrine Gemstone": MeterItem("FLAWLESS_CITRINE_GEM", "bazaar", 60_000),
    "Flawless Peridot Gemstone": MeterItem("FLAWLESS_PERIDOT_GEM", "bazaar", 60_000),
    "Flawless Aquamarine Gemstone": MeterItem("FLAWLESS_AQUAMARINE_GEM", "bazaar", 60_000),
    "Refined Umber": MeterItem("REFINED_UMBER", "bazaar", 60_000),
    "Refined Tungsten": MeterItem("REFINED_TUNGSTEN", "bazaar", 60_000),
    "Glacite Amalgamation": MeterItem("GLACITE_AMALGAMATION", "bazaar", 60_000),
    "Enchanted Book (Ice Cold I)": MeterItem("ENCHANTMENT_ICE_COLD;1", "bazaar", 60_000),
    "Blue Goblin Egg": MeterItem("GOBLIN_EGG_BLUE", "bazaar", 60_000),
    "Opal Crystal": MeterItem("OPAL_CRYSTAL", "untradeable", 75_000),
    "Onyx Crystal": MeterItem("ONYX_CRYSTAL", "untradeable", 75_000),
    "Peridot Crystal": MeterItem("PERIDOT_CRYSTAL", "untradeable", 75_000),
    "Aquamarine Crystal": MeterItem("AQUAMARINE_CRYSTAL", "untradeable", 75_000),
    "Citrine Crystal": MeterItem("CITRINE_CRYSTAL", "untradeable", 75_000),
    "Dwarven O's Metallic Minis": MeterItem("DWARVEN_OS_METALLIC_MINIS", "bazaar", 75_000),
    "Umber Key": MeterItem("UMBER_KEY", "bazaar", 100_000),
    "Tungsten Key": MeterItem("TUNGSTEN_KEY", "bazaar", 100_000),
    "Mithril Plate": MeterItem("MITHRIL_PLATE", "bazaar", 150_000),
    "Umber Plate": MeterItem("UMBER_PLATE", "bazaar", 300_000),
    "Tungsten Plate": MeterItem("TUNGSTEN_PLATE", "bazaar", 300_000),
    "Frozen Scute": MeterItem("FROZEN_SCUTE", "bazaar", 750_000),
    "Caged Wisp": MeterItem("CAGED_WISP", "auction", 1_250_000),
    "Skeleton Key": MeterItem("SKELETON_KEY", "bazaar", 1_250_000),
    "Shattered Locket": MeterItem("SHATTERED_PENDANT", "auction", 2_500_000),
}
FROSTBITTEN_DYE = MeterItem("DYE_FROSTBITTEN", "auction", 5_000_000)


class Corpse(NamedTuple):
    """Loot table of a corpse type; ``loot`` lists the (weight, amount) stacks of each meter item."""

    exp: int
    average_rolls: float
    dye_roll_chance: float
    total_weight: int
    loot: dict[str, tuple[tuple[int, int], ...]]


_FLAWLESS_GEMS = ("Onyx", "Citrine", "Peridot", "Aquamarine")
_CRYSTALS = ("Opal", "Onyx", "Peridot", "Aquamarine", "Citrine")

_TUNGSTEN_OR_UMBER = Corpse(
    2_500,
    5.5,
    0.00004,
    6_640,
    {
        "Dead Man's Chestplate": ((100, 1),),
        **{f"Flawless {gem} Gemstone": ((25, 1),) for gem in _FLAWLESS_GEMS},
        "Refined Umber": ((20, 1),),
        "Refined Tungsten": ((20, 1),),
        "Glacite Amalgamation": ((20, 1),),
        "Enchanted Book (Ice Cold I)": ((80, 1),),
        "Blue Goblin Egg": ((80, 1),),
        **{f"{crystal} Crystal": ((40, 1),) for crystal in _CRYSTALS},
        "Dwarven O's Metallic Minis": ((20, 1),),
        "Umber Key": ((10, 1),),
        "Tungsten Key": ((10, 1),),
        "Mithril Plate": ((10, 1),),
        "Umber Plate": ((5, 1),),
        "Tungsten Plate": ((5, 1),),
        "Frozen Scute": ((4, 1),),
        "Caged Wisp": ((2, 1),),
        "Skeleton Key": ((4, 1),),
    },
)

CORPSES = {
    "lapis": Corpse(
        500,
        4.5,
        0.000004,
        16_750,
        {
            "Refined Umber": ((25, 1),),
            "Refined Tungsten": ((25, 1),),
            "Glacite Amalgamation": ((25, 1),),
            "Umber Key": ((25, 1),),
            "Tungsten Key": ((25, 1),),
        },
    ),
    "tungsten": _TUNGSTEN_OR_UMBER,
    "umber": _TUNGSTEN_OR_UMBER,
    # Also drops Dead Man's Chestplate, left out because its weight is unknown.
    "vanguard": Corpse(
        25_000,
        6.5,
        0.0001,
        3_515,
        {
            **{f"Flawless {gem} Gemstone": ((80, 2), (160, 1)) for gem in _FLAWLESS_GEMS},
            "Refined Umber": ((80, 2), (160, 1)),
            "Refined Tungsten": ((80, 2), (160, 1)),
            "Glacite Amalgamation": ((40, 4), (80, 2), (160, 1)),
            "Enchanted Book (Ice Cold I)": ((160, 1),),
            "Blue Goblin Egg": ((80, 2), (160, 1)),
            **{f"{crystal} Crystal": ((120, 1),) for crystal in _CRYSTALS},
            "Dwarven O's Metallic Minis": ((120, 1),),
            "Umber Key": ((20, 4), (40, 2), (80, 1)),
            "Tungsten Key": ((20, 4), (40, 2), (80, 1)),
            "Mithril Plate": ((60, 1),),
            "Umber Plate": ((30, 1),),
            "Tungsten Plate": ((30, 1),),
            "Frozen Scute": ((10, 1),),
            "Caged Wisp": ((10, 1),),
            "Skeleton Key": ((10, 1),),
            "Shattered Locket": ((5, 1),),
        },
    ),
}
