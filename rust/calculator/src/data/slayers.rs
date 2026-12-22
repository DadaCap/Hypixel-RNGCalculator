//! Selectable drops of each slayer boss, as listed on the wiki for SkyBlock 0.27.3.

use super::SlayerItem;
use crate::meter::Market::{Auction, Bazaar};

pub const ZOMBIE: &[SlayerItem] = &[
    SlayerItem::new("DYE_MATCHA", "Matcha Dye", 0.001, 1, Auction)
        .chances(&[(1, 4e-05), (2, 0.0001), (3, 0.0002), (4, 0.0004), (5, 0.001)])
        .required(25_000_000),
    SlayerItem::new("FOUL_FLESH", "Foul Flesh", 10.0, 2, Bazaar).amounts(&[(4, 2.0), (5, 3.0)]),
    SlayerItem::new("RUNE_ZOMBIE_SLAYER;1", "Pestilence Rune I", 0.25, 2, Auction),
    SlayerItem::new("UNDEAD_CATALYST", "Undead Catalyst", 1.0, 2, Bazaar),
    SlayerItem::new("REVENANT_CATALYST", "Revenant Catalyst", 0.5, 2, Bazaar),
    SlayerItem::new("SHARD_REVENANT", "Revenant Shard", 1.0, 3, Bazaar),
    SlayerItem::new("ENCHANTMENT_SMITE;6", "Enchanted Book (Smite VI)", 0.25, 3, Bazaar),
    SlayerItem::new("BEHEADED_HORROR", "Beheaded Horror", 0.1, 3, Auction),
    SlayerItem::new("SHARD_PARAGON", "Paragon Shard", 0.2, 4, Bazaar).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("RUNE_SNAKE;1", "Snake Rune I", 0.15, 4, Auction),
    SlayerItem::new("FESTERING_MAGGOT", "Festering Maggot", 0.1, 4, Bazaar),
    SlayerItem::new("SCYTHE_BLADE", "Scythe Blade", 0.2, 4, Auction).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("REVENANT_VISCERA", "Revenant Viscera", 10.0, 5, Bazaar),
    SlayerItem::new("SEVERED_HAND", "Severed Hand", 0.075, 5, Bazaar),
    SlayerItem::new("SHARD_OF_THE_SHREDDED", "Shredded Sinew", 0.1, 5, Auction),
    SlayerItem::new("WARDEN_HEART", "Warden Heart", 0.02, 5, Auction),
];

pub const SPIDER: &[SlayerItem] = &[
    SlayerItem::new("DYE_BRICK_RED", "Brick Red Dye", 0.001, 1, Auction)
        .chances(&[(1, 4e-05), (2, 0.0001), (3, 0.0002), (4, 0.0004), (5, 0.001)])
        .required(25_000_000),
    SlayerItem::new("TOXIC_ARROW_POISON", "Toxic Arrow Poison", 5.0, 2, Bazaar).amounts(&[
        (2, 8.0),
        (3, 16.0),
        (4, 32.0),
        (5, 64.0),
    ]),
    SlayerItem::new("RUNE_BITE;1", "Bite Rune I", 0.25, 2, Auction),
    SlayerItem::new("RUNE_DARKNESS_WITHIN;1", "Darkness Within Rune I", 0.25, 4, Auction),
    SlayerItem::new("SHARD_PRIMORDIAL", "Primordial Shard", 1.0, 5, Bazaar),
    SlayerItem::new("SPIDER_CATALYST", "Spider Catalyst", 1.0, 2, Bazaar),
    SlayerItem::new("ENCHANTMENT_BANE_OF_ARTHROPODS;6", "Enchanted Book (Bane of Arthropods VI)", 0.25, 3, Bazaar),
    SlayerItem::new("TARANTULA_CATALYST", "Tarantula Catalyst", 0.5, 3, Bazaar),
    SlayerItem::new("FLY_SWATTER", "Fly Swatter", 0.25, 3, Bazaar),
    SlayerItem::new("SHARD_PARAGON", "Paragon Shard", 0.2, 4, Bazaar).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("VIAL_OF_VENOM", "Vial of Venom", 0.1, 4, Bazaar),
    SlayerItem::new("TARANTULA_TALISMAN", "Tarantula Talisman", 0.25, 3, Auction),
    SlayerItem::new("DIGESTED_MOSQUITO", "Digested Mosquito", 0.1, 4, Auction),
    SlayerItem::new("TARANTULA_SILK", "Tarantula Silk", 5.0, 5, Bazaar),
    SlayerItem::new("SHRIVELED_WASP", "Shriveled Wasp", 0.2, 5, Auction),
    SlayerItem::new("ENSNARED_SNAIL", "Ensnared Snail", 0.075, 5, Bazaar),
    SlayerItem::new("PRIMORDIAL_EYE", "Primordial Eye", 0.02, 5, Auction),
];

pub const WOLF: &[SlayerItem] = &[
    SlayerItem::new("HAMSTER_WHEEL", "Hamster Wheel", 5.0, 2, Bazaar).amounts(&[
        (2, 1.0),
        (3, 2.0),
        (4, 3.0),
        (5, 4.0),
    ]),
    SlayerItem::new("RUNE_SPIRIT;1", "Spirit Rune I", 0.25, 2, Auction),
    SlayerItem::new("ENCHANTMENT_CRITICAL;6", "Enchanted Book (Critical VI)", 0.25, 3, Bazaar),
    SlayerItem::new("FURBALL", "Furball", 1.0, 3, Bazaar),
    SlayerItem::new("RED_CLAW_EGG", "Red Claw Egg", 0.2, 3, Auction),
    SlayerItem::new("SHARD_PARAGON", "Paragon Shard", 0.2, 4, Bazaar).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("RUNE_COUTURE;1", "Couture Rune I", 0.15, 4, Auction),
    SlayerItem::new("OVERFLUX_CAPACITOR", "Overflux Capacitor", 0.1, 4, Auction),
    SlayerItem::new("GRIZZLY_BAIT", "Grizzly Salmon", 0.1, 4, Auction),
    SlayerItem::new("DYE_CELESTE", "Celeste Dye", 0.001, 1, Auction)
        .chances(&[(1, 4e-05), (2, 0.0001), (3, 0.0002), (4, 0.0004), (5, 0.001)])
        .required(25_000_000),
];

pub const ENDERMAN: &[SlayerItem] = &[
    SlayerItem::new("DYE_BYZANTIUM", "Byzantium Dye", 0.001, 1, Auction)
        .chances(&[(1, 4e-05), (2, 0.0001), (3, 0.0002), (4, 0.0004), (5, 0.001)])
        .required(25_000_000),
    SlayerItem::new("TWILIGHT_ARROW_POISON", "Twilight Arrow Poison", 5.0, 2, Bazaar).amounts(&[
        (2, 16.0),
        (3, 32.0),
        (4, 64.0),
    ]),
    SlayerItem::new("SUMMONING_EYE", "Summoning Eye", 1.0, 2, Bazaar),
    SlayerItem::new("RUNE_ENDERSNAKE;1", "Endersnake Rune I", 0.25, 2, Auction),
    SlayerItem::new("ENCHANTMENT_MANA_STEAL;1", "Enchanted Book (Mana Steal I)", 2.5, 3, Bazaar),
    SlayerItem::new("TRANSMISSION_TUNER", "Transmission Tuner", 2.5, 3, Bazaar),
    SlayerItem::new("HAZMAT_ENDERMAN", "Hazmat Enderman", 1.0, 3, Bazaar),
    SlayerItem::new("NULL_ATOM", "Null Atom", 5.0, 3, Bazaar),
    SlayerItem::new("ENCHANTMENT_BIG_BRAIN;3", "Enchanted Book (Big Brain III)", 0.25, 3, Bazaar),
    SlayerItem::new("POCKET_ESPRESSO_MACHINE", "Pocket Espresso Machine", 0.5, 4, Auction),
    SlayerItem::new("SHARD_PARAGON", "Paragon Shard", 0.2, 4, Bazaar).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("ENCHANTMENT_SMARTY_PANTS;1", "Enchanted Book (Smarty Pants I)", 2.0, 4, Bazaar),
    SlayerItem::new("RUNE_DRAGON;1", "End Rune I", 0.5, 4, Auction),
    SlayerItem::new("HANDY_BLOOD_CHALICE", "Handy Blood Chalice", 0.25, 4, Auction),
    SlayerItem::new("SINFUL_DICE", "Sinful Dice", 0.25, 4, Auction),
    SlayerItem::new(
        "EXCEEDINGLY_RARE_ENDER_ARTIFACT_UPGRADER",
        "Exceedingly Rare Ender Artifact Upgrade",
        0.05,
        4,
        Auction,
    ),
    SlayerItem::new("ETHERWARP_MERGER", "Etherwarp Merger", 0.5, 4, Auction),
    SlayerItem::new("PET_SKIN_ENDERMAN_SLAYER", "Void Conqueror Enderman Skin", 0.25, 4, Auction),
    SlayerItem::new("RUNE_ENCHANT;1", "Enchant Rune I", 0.075, 4, Auction),
    SlayerItem::new("ENDSTONE_IDOL", "End Stone Idol", 0.075, 4, Bazaar),
    SlayerItem::new("JUDGEMENT_CORE", "Judgement Core", 0.075, 4, Auction),
];

pub const BLAZE: &[SlayerItem] = &[
    SlayerItem::new("DYE_FLAME", "Flame Dye", 0.001, 1, Auction)
        .chances(&[(1, 4e-05), (2, 0.0001), (3, 0.0002), (4, 0.0004), (5, 0.001)])
        .required(25_000_000),
    SlayerItem::new("ENCHANTED_BLAZE_POWDER", "Enchanted Blaze Powder", 5.0, 2, Bazaar).amounts(&[
        (2, 2.0),
        (3, 8.0),
        (4, 16.0),
    ]),
    SlayerItem::new("ARROW_BUNDLE_MAGMA", "Bundle of Magma Arrows", 5.0, 2, Bazaar),
    SlayerItem::new("WISP_ICE_FLAVORED_WATER", "Wisp's Ice-Flavored Water I", 2.5, 2, Auction),
    SlayerItem::new("RUNE_LAVATEARS;1", "Lavatears Rune I", 2.5, 2, Auction),
    SlayerItem::new("MANA_DISINTEGRATOR", "Mana Disintegrator", 2.5, 2, Bazaar),
    SlayerItem::new("SCORCHED_BOOKS", "Scorched Books", 1.0, 2, Bazaar),
    SlayerItem::new("CRUDE_GABAGOOL_DISTILLATE", "Gabagool Distillate", 5.0, 2, Bazaar).amounts(&[
        (2, 4.0),
        (3, 16.0),
        (4, 32.0),
    ]),
    SlayerItem::new("KELVIN_INVERTER", "Kelvin Inverter", 2.5, 2, Bazaar),
    SlayerItem::new("SHARD_INFERNO_DEMONLORD", "Inferno Demonlord Shard", 2.0, 2, Bazaar),
    SlayerItem::new("SCORCHED_POWER_CRYSTAL", "Scorched Power Crystal", 2.5, 3, Bazaar),
    SlayerItem::new("ARCHFIEND_DICE", "Archfiend Dice", 1.0, 3, Auction),
    SlayerItem::new("ENCHANTMENT_SMOLDERING;6", "Enchanted Book (Smoldering VI)", 0.25, 3, Bazaar),
    SlayerItem::new("FINE_OPAL_GEM", "Fine Opal Gemstone", 2.5, 4, Bazaar).amounts(&[(4, 1.5)]),
    SlayerItem::new("SHARD_PARAGON", "Paragon Shard", 0.2, 4, Bazaar).chances(&[(4, 0.1), (5, 0.2)]),
    SlayerItem::new("ENCHANTMENT_ULTIMATE_REITERATE;1", "Enchanted Book (Duplex I)", 2.0, 4, Bazaar),
    SlayerItem::new("RUNE_FIERY_BURST;1", "Fiery Burst Rune I", 0.25, 4, Auction),
    SlayerItem::new("HIGH_CLASS_ARCHFIEND_DICE", "High Class Archfiend Dice", 0.25, 4, Auction),
    SlayerItem::new("SUBZERO_INVERTER", "Subzero Inverter", 0.1, 4, Bazaar),
    SlayerItem::new("WILSON_ENGINEERING_PLANS", "Wilson's Engineering Plans", 0.1, 4, Auction),
    SlayerItem::new("ENCHANTMENT_SHARPNESS;7", "Enchanted Book (Sharpness VII)", 0.05, 4, Bazaar),
];

pub const VAMPIRE: &[SlayerItem] = &[
    SlayerItem::new("DYE_SANGRIA", "Sangria Dye", 0.02, 1, Auction)
        .chances(&[(1, 0.004), (2, 0.005), (3, 0.006666666666666667), (4, 0.01), (5, 0.02)])
        .required(500_000),
    SlayerItem::new("ENCHANTED_BOOK_BUNDLE_QUANTUM", "Enchanted Book Bundle (Quantum III)", 10.0, 2, Auction),
    SlayerItem::new("RUNE_SOULTWIST;1", "Soultwist Rune I", 10.0, 2, Auction),
    SlayerItem::new("BUBBA_BLISTER", "Bubba Blister", 7.5, 2, Bazaar),
    SlayerItem::new("CHOCOLATE_CHIP", "Fang-tastic Chocolate Chip", 7.5, 2, Bazaar),
    SlayerItem::new("GUARDIAN_LUCKY_BLOCK", "Guardian Lucky Block", 5.0, 3, Bazaar),
    SlayerItem::new("MCGRUBBER_BURGER", "McGrubber's Burger", 2.5, 4, Auction),
    SlayerItem::new("UNFANGED_VAMPIRE_PART", "Unfanged Vampire Part", 1.0, 4, Auction),
    SlayerItem::new("ENCHANTED_BOOK_BUNDLE_THE_ONE", "Enchanted Book Bundle (The One)", 1.75, 5, Auction),
];
