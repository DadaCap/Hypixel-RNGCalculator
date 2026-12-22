//! Loot of the Crystal Nucleus Bundle and of Frozen Corpses, from the wiki (December 2026).

use super::{Corpse, MeterItem};
use crate::meter::Market::{Auction, Bazaar, Untradeable};

pub const NUCLEUS_TOTAL_WEIGHT: f64 = 307212.0;
/// Items with their weight.
pub const NUCLEUS_LOOT: &[(MeterItem, f64)] = &[
    (MeterItem::new("PICKONIMBUS", "Pickonimbus 2000", Auction, 4_000), 10000.0),
    (MeterItem::new("PREHISTORIC_EGG", "Prehistoric Egg", Auction, 8_000), 5000.0),
    (MeterItem::new("DIVAN_FRAGMENT", "Divan Fragment", Bazaar, 8_000), 6000.0),
    (MeterItem::new("RUBY_CRYSTAL", "Ruby Crystal", Untradeable, 8_000), 2500.0),
    (MeterItem::new("JASPER_CRYSTAL", "Jasper Crystal", Untradeable, 10_000), 2500.0),
    (MeterItem::new("HELIX", "Helix Fossil", Bazaar, 10_000), 4000.0),
    (MeterItem::new("ENCHANTMENT_LAPIDARY;1", "Enchanted Book (Lapidary I)", Bazaar, 10_000), 4000.0),
    (MeterItem::new("DWARVEN_OS_GEMSTONE_GRAHAMS", "Dwarven O's Gemstone Grahams", Bazaar, 20_000), 1450.0),
    (MeterItem::new("JADERALD", "Jaderald", Bazaar, 20_000), 1450.0),
    (MeterItem::new("ENCHANTMENT_FORTUNE;4", "Enchanted Book (Fortune IV)", Bazaar, 35_000), 700.0),
    (MeterItem::new("GEMSTONE_MIXTURE", "Gemstone Mixture", Bazaar, 35_000), 700.0),
    (MeterItem::new("PRECIOUS_PEARL", "Precious Pearl", Bazaar, 50_000), 500.0),
    (MeterItem::new("CLAW_FOSSIL", "Claw Fossil", Bazaar, 50_000), 500.0),
    (MeterItem::new("RECALL_POTION", "Recall Potion", Auction, 100_000), 250.0),
    (MeterItem::new("PET_ITEM_QUICK_CLAW", "Quick Claw", Auction, 450_000), 50.0),
    (MeterItem::new("DIVAN_ALLOY", "Divan's Alloy", Auction, 1_000_000), 17.0),
];
pub const JADE_DYE: MeterItem = MeterItem::new("DYE_JADE", "Jade Dye", Auction, 2_500_000);
pub const JADE_DYE_ROLL_CHANCE: f64 = 0.00001;

pub const CORPSE_NAMES: &[&str] = &["lapis", "tungsten", "umber", "vanguard"];
pub const FROSTBITTEN_DYE: MeterItem = MeterItem::new("DYE_FROSTBITTEN", "Frostbitten Dye", Auction, 5_000_000);

pub fn corpse(name: &str) -> &'static Corpse {
    match name {
        "lapis" => &LAPIS,
        "tungsten" | "umber" => &TUNGSTEN_OR_UMBER,
        "vanguard" => &VANGUARD,
        _ => unreachable!("unknown corpse {name}"),
    }
}

static LAPIS: Corpse = Corpse {
    exp: 500.0,
    average_rolls: 4.5,
    dye_roll_chance: 0.000004,
    total_weight: 16750.0,
    loot: &[
        (MeterItem::new("REFINED_UMBER", "Refined Umber", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("REFINED_TUNGSTEN", "Refined Tungsten", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("GLACITE_AMALGAMATION", "Glacite Amalgamation", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("UMBER_KEY", "Umber Key", Bazaar, 100_000), &[(25.0, 1.0)]),
        (MeterItem::new("TUNGSTEN_KEY", "Tungsten Key", Bazaar, 100_000), &[(25.0, 1.0)]),
    ],
};

static TUNGSTEN_OR_UMBER: Corpse = Corpse {
    exp: 2500.0,
    average_rolls: 5.5,
    dye_roll_chance: 0.000040,
    total_weight: 6640.0,
    loot: &[
        (MeterItem::new("DEAD_MANS_CHESTPLATE", "Dead Man's Chestplate", Auction, 12_000), &[(100.0, 1.0)]),
        (MeterItem::new("FLAWLESS_ONYX_GEM", "Flawless Onyx Gemstone", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("FLAWLESS_CITRINE_GEM", "Flawless Citrine Gemstone", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("FLAWLESS_PERIDOT_GEM", "Flawless Peridot Gemstone", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("FLAWLESS_AQUAMARINE_GEM", "Flawless Aquamarine Gemstone", Bazaar, 60_000), &[(25.0, 1.0)]),
        (MeterItem::new("REFINED_UMBER", "Refined Umber", Bazaar, 60_000), &[(20.0, 1.0)]),
        (MeterItem::new("REFINED_TUNGSTEN", "Refined Tungsten", Bazaar, 60_000), &[(20.0, 1.0)]),
        (MeterItem::new("GLACITE_AMALGAMATION", "Glacite Amalgamation", Bazaar, 60_000), &[(20.0, 1.0)]),
        (MeterItem::new("ENCHANTMENT_ICE_COLD;1", "Enchanted Book (Ice Cold I)", Bazaar, 60_000), &[(80.0, 1.0)]),
        (MeterItem::new("GOBLIN_EGG_BLUE", "Blue Goblin Egg", Bazaar, 60_000), &[(80.0, 1.0)]),
        (MeterItem::new("OPAL_CRYSTAL", "Opal Crystal", Untradeable, 75_000), &[(40.0, 1.0)]),
        (MeterItem::new("ONYX_CRYSTAL", "Onyx Crystal", Untradeable, 75_000), &[(40.0, 1.0)]),
        (MeterItem::new("PERIDOT_CRYSTAL", "Peridot Crystal", Untradeable, 75_000), &[(40.0, 1.0)]),
        (MeterItem::new("AQUAMARINE_CRYSTAL", "Aquamarine Crystal", Untradeable, 75_000), &[(40.0, 1.0)]),
        (MeterItem::new("CITRINE_CRYSTAL", "Citrine Crystal", Untradeable, 75_000), &[(40.0, 1.0)]),
        (MeterItem::new("DWARVEN_OS_METALLIC_MINIS", "Dwarven O's Metallic Minis", Bazaar, 75_000), &[(20.0, 1.0)]),
        (MeterItem::new("UMBER_KEY", "Umber Key", Bazaar, 100_000), &[(10.0, 1.0)]),
        (MeterItem::new("TUNGSTEN_KEY", "Tungsten Key", Bazaar, 100_000), &[(10.0, 1.0)]),
        (MeterItem::new("MITHRIL_PLATE", "Mithril Plate", Bazaar, 150_000), &[(10.0, 1.0)]),
        (MeterItem::new("UMBER_PLATE", "Umber Plate", Bazaar, 300_000), &[(5.0, 1.0)]),
        (MeterItem::new("TUNGSTEN_PLATE", "Tungsten Plate", Bazaar, 300_000), &[(5.0, 1.0)]),
        (MeterItem::new("FROZEN_SCUTE", "Frozen Scute", Bazaar, 750_000), &[(4.0, 1.0)]),
        (MeterItem::new("CAGED_WISP", "Caged Wisp", Auction, 1_250_000), &[(2.0, 1.0)]),
        (MeterItem::new("SKELETON_KEY", "Skeleton Key", Bazaar, 1_250_000), &[(4.0, 1.0)]),
    ],
};

// Also drops Dead Man's Chestplate, left out because its weight is unknown.
static VANGUARD: Corpse = Corpse {
    exp: 25000.0,
    average_rolls: 6.5,
    dye_roll_chance: 0.000100,
    total_weight: 3515.0,
    loot: &[
        (MeterItem::new("FLAWLESS_ONYX_GEM", "Flawless Onyx Gemstone", Bazaar, 60_000), &[(80.0, 2.0), (160.0, 1.0)]),
        (
            MeterItem::new("FLAWLESS_CITRINE_GEM", "Flawless Citrine Gemstone", Bazaar, 60_000),
            &[(80.0, 2.0), (160.0, 1.0)],
        ),
        (
            MeterItem::new("FLAWLESS_PERIDOT_GEM", "Flawless Peridot Gemstone", Bazaar, 60_000),
            &[(80.0, 2.0), (160.0, 1.0)],
        ),
        (
            MeterItem::new("FLAWLESS_AQUAMARINE_GEM", "Flawless Aquamarine Gemstone", Bazaar, 60_000),
            &[(80.0, 2.0), (160.0, 1.0)],
        ),
        (MeterItem::new("REFINED_UMBER", "Refined Umber", Bazaar, 60_000), &[(80.0, 2.0), (160.0, 1.0)]),
        (MeterItem::new("REFINED_TUNGSTEN", "Refined Tungsten", Bazaar, 60_000), &[(80.0, 2.0), (160.0, 1.0)]),
        (
            MeterItem::new("GLACITE_AMALGAMATION", "Glacite Amalgamation", Bazaar, 60_000),
            &[(40.0, 4.0), (80.0, 2.0), (160.0, 1.0)],
        ),
        (MeterItem::new("ENCHANTMENT_ICE_COLD;1", "Enchanted Book (Ice Cold I)", Bazaar, 60_000), &[(160.0, 1.0)]),
        (MeterItem::new("GOBLIN_EGG_BLUE", "Blue Goblin Egg", Bazaar, 60_000), &[(80.0, 2.0), (160.0, 1.0)]),
        (MeterItem::new("OPAL_CRYSTAL", "Opal Crystal", Untradeable, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("ONYX_CRYSTAL", "Onyx Crystal", Untradeable, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("PERIDOT_CRYSTAL", "Peridot Crystal", Untradeable, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("AQUAMARINE_CRYSTAL", "Aquamarine Crystal", Untradeable, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("CITRINE_CRYSTAL", "Citrine Crystal", Untradeable, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("DWARVEN_OS_METALLIC_MINIS", "Dwarven O's Metallic Minis", Bazaar, 75_000), &[(120.0, 1.0)]),
        (MeterItem::new("UMBER_KEY", "Umber Key", Bazaar, 100_000), &[(20.0, 4.0), (40.0, 2.0), (80.0, 1.0)]),
        (MeterItem::new("TUNGSTEN_KEY", "Tungsten Key", Bazaar, 100_000), &[(20.0, 4.0), (40.0, 2.0), (80.0, 1.0)]),
        (MeterItem::new("MITHRIL_PLATE", "Mithril Plate", Bazaar, 150_000), &[(60.0, 1.0)]),
        (MeterItem::new("UMBER_PLATE", "Umber Plate", Bazaar, 300_000), &[(30.0, 1.0)]),
        (MeterItem::new("TUNGSTEN_PLATE", "Tungsten Plate", Bazaar, 300_000), &[(30.0, 1.0)]),
        (MeterItem::new("FROZEN_SCUTE", "Frozen Scute", Bazaar, 750_000), &[(10.0, 1.0)]),
        (MeterItem::new("CAGED_WISP", "Caged Wisp", Auction, 1_250_000), &[(10.0, 1.0)]),
        (MeterItem::new("SKELETON_KEY", "Skeleton Key", Bazaar, 1_250_000), &[(10.0, 1.0)]),
        (MeterItem::new("SHATTERED_PENDANT", "Shattered Locket", Auction, 2_500_000), &[(5.0, 1.0)]),
    ],
};
