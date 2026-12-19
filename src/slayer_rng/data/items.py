"""Selectable drops of each slayer boss, as listed on the wiki for SkyBlock 0.27.3."""

from ..core.models import SlayerItem, SlayerType

_DYE_REQUIRED_EXP = 25_000_000
_DYE_CHANCES = {1: 0.00004, 2: 0.0001, 3: 0.0002, 4: 0.0004, 5: 0.001}
_PARAGON_CHANCES = {4: 0.1, 5: 0.2}


def _dye(skyblock_id: str, name: str) -> SlayerItem:
    return SlayerItem(
        skyblock_id,
        name,
        _DYE_CHANCES[5],
        1,
        "auction",
        chance_by_tier=_DYE_CHANCES,
        fixed_required_exp=_DYE_REQUIRED_EXP,
    )


_PARAGON_SHARD = SlayerItem("SHARD_PARAGON", "Paragon Shard", _PARAGON_CHANCES[5], 4, chance_by_tier=_PARAGON_CHANCES)

_ZOMBIE_ITEMS = [
    _dye("DYE_MATCHA", "Matcha Dye"),
    SlayerItem("FOUL_FLESH", "Foul Flesh", 10, 2, amount_by_tier={4: 2, 5: 3}),
    SlayerItem("RUNE_ZOMBIE_SLAYER;1", "Pestilence Rune I", 0.25, 2, "auction"),
    SlayerItem("UNDEAD_CATALYST", "Undead Catalyst", 1, 2),
    SlayerItem("REVENANT_CATALYST", "Revenant Catalyst", 0.5, 2),
    SlayerItem("SHARD_REVENANT", "Revenant Shard", 1, 3),
    SlayerItem("ENCHANTMENT_SMITE;6", "Enchanted Book (Smite VI)", 0.25, 3),
    SlayerItem("BEHEADED_HORROR", "Beheaded Horror", 0.1, 3, "auction"),
    _PARAGON_SHARD,
    SlayerItem("RUNE_SNAKE;1", "Snake Rune I", 0.15, 4, "auction"),
    SlayerItem("FESTERING_MAGGOT", "Festering Maggot", 0.1, 4),
    SlayerItem("SCYTHE_BLADE", "Scythe Blade", 0.2, 4, "auction", chance_by_tier={4: 0.1, 5: 0.2}),
    SlayerItem("REVENANT_VISCERA", "Revenant Viscera", 10, 5),
    SlayerItem("SEVERED_HAND", "Severed Hand", 0.075, 5),
    SlayerItem("SHARD_OF_THE_SHREDDED", "Shredded Sinew", 0.1, 5, "auction"),
    SlayerItem("WARDEN_HEART", "Warden Heart", 0.02, 5, "auction"),
]

_SPIDER_ITEMS = [
    _dye("DYE_BRICK_RED", "Brick Red Dye"),
    SlayerItem("TOXIC_ARROW_POISON", "Toxic Arrow Poison", 5, 2, amount_by_tier={2: 8, 3: 16, 4: 32, 5: 64}),
    SlayerItem("RUNE_BITE;1", "Bite Rune I", 0.25, 2, "auction"),
    SlayerItem("RUNE_DARKNESS_WITHIN;1", "Darkness Within Rune I", 0.25, 4, "auction"),
    SlayerItem("SHARD_PRIMORDIAL", "Primordial Shard", 1, 5),
    SlayerItem("SPIDER_CATALYST", "Spider Catalyst", 1, 2),
    SlayerItem("ENCHANTMENT_BANE_OF_ARTHROPODS;6", "Enchanted Book (Bane of Arthropods VI)", 0.25, 3),
    SlayerItem("TARANTULA_CATALYST", "Tarantula Catalyst", 0.5, 3),
    SlayerItem("FLY_SWATTER", "Fly Swatter", 0.25, 3),
    _PARAGON_SHARD,
    SlayerItem("VIAL_OF_VENOM", "Vial of Venom", 0.1, 4),
    SlayerItem("TARANTULA_TALISMAN", "Tarantula Talisman", 0.25, 3, "auction"),
    SlayerItem("DIGESTED_MOSQUITO", "Digested Mosquito", 0.1, 4, "auction"),
    SlayerItem("TARANTULA_SILK", "Tarantula Silk", 5, 5),
    SlayerItem("SHRIVELED_WASP", "Shriveled Wasp", 0.2, 5, "auction"),
    SlayerItem("ENSNARED_SNAIL", "Ensnared Snail", 0.075, 5),
    SlayerItem("PRIMORDIAL_EYE", "Primordial Eye", 0.02, 5, "auction"),
]

_WOLF_ITEMS = [
    SlayerItem("HAMSTER_WHEEL", "Hamster Wheel", 5, 2, amount_by_tier={2: 1, 3: 2, 4: 3, 5: 4}),
    SlayerItem("RUNE_SPIRIT;1", "Spirit Rune I", 0.25, 2, "auction"),
    SlayerItem("ENCHANTMENT_CRITICAL;6", "Enchanted Book (Critical VI)", 0.25, 3),
    SlayerItem("FURBALL", "Furball", 1, 3),
    SlayerItem("RED_CLAW_EGG", "Red Claw Egg", 0.2, 3, "auction"),
    _PARAGON_SHARD,
    SlayerItem("RUNE_COUTURE;1", "Couture Rune I", 0.15, 4, "auction"),
    SlayerItem("OVERFLUX_CAPACITOR", "Overflux Capacitor", 0.1, 4, "auction"),
    SlayerItem("GRIZZLY_BAIT", "Grizzly Salmon", 0.1, 4, "auction"),
    _dye("DYE_CELESTE", "Celeste Dye"),
]

_ENDERMAN_ITEMS = [
    _dye("DYE_BYZANTIUM", "Byzantium Dye"),
    SlayerItem("TWILIGHT_ARROW_POISON", "Twilight Arrow Poison", 5, 2, amount_by_tier={2: 16, 3: 32, 4: 64}),
    SlayerItem("SUMMONING_EYE", "Summoning Eye", 1, 2),
    SlayerItem("RUNE_ENDERSNAKE;1", "Endersnake Rune I", 0.25, 2, "auction"),
    SlayerItem("ENCHANTMENT_MANA_STEAL;1", "Enchanted Book (Mana Steal I)", 2.5, 3),
    SlayerItem("TRANSMISSION_TUNER", "Transmission Tuner", 2.5, 3),
    SlayerItem("HAZMAT_ENDERMAN", "Hazmat Enderman", 1, 3),
    SlayerItem("NULL_ATOM", "Null Atom", 5, 3),
    SlayerItem("ENCHANTMENT_BIG_BRAIN;3", "Enchanted Book (Big Brain III)", 0.25, 3),
    SlayerItem("POCKET_ESPRESSO_MACHINE", "Pocket Espresso Machine", 0.5, 4, "auction"),
    _PARAGON_SHARD,
    SlayerItem("ENCHANTMENT_SMARTY_PANTS;1", "Enchanted Book (Smarty Pants I)", 2, 4),
    SlayerItem("RUNE_DRAGON;1", "End Rune I", 0.5, 4, "auction"),
    SlayerItem("HANDY_BLOOD_CHALICE", "Handy Blood Chalice", 0.25, 4, "auction"),
    SlayerItem("SINFUL_DICE", "Sinful Dice", 0.25, 4, "auction"),
    SlayerItem(
        "EXCEEDINGLY_RARE_ENDER_ARTIFACT_UPGRADER", "Exceedingly Rare Ender Artifact Upgrade", 0.05, 4, "auction"
    ),
    SlayerItem("ETHERWARP_MERGER", "Etherwarp Merger", 0.5, 4, "auction"),
    SlayerItem("PET_SKIN_ENDERMAN_SLAYER", "Void Conqueror Enderman Skin", 0.25, 4, "auction"),
    SlayerItem("RUNE_ENCHANT;1", "Enchant Rune I", 0.075, 4, "auction"),
    SlayerItem("ENDSTONE_IDOL", "End Stone Idol", 0.075, 4),
    SlayerItem("JUDGEMENT_CORE", "Judgement Core", 0.075, 4, "auction"),
]

# From the boss page: the wiki's copy of this meter menu still shows the loot table from before 0.27.3.
_BLAZE_ITEMS = [
    _dye("DYE_FLAME", "Flame Dye"),
    SlayerItem("ENCHANTED_BLAZE_POWDER", "Enchanted Blaze Powder", 5, 2, amount_by_tier={2: 2, 3: 8, 4: 16}),
    SlayerItem("ARROW_BUNDLE_MAGMA", "Bundle of Magma Arrows", 5, 2),
    # No price source lists this potion; the id is a placeholder.
    SlayerItem("WISP_ICE_FLAVORED_WATER", "Wisp's Ice-Flavored Water I", 2.5, 2, "auction"),
    SlayerItem("RUNE_LAVATEARS;1", "Lavatears Rune I", 2.5, 2, "auction"),
    SlayerItem("MANA_DISINTEGRATOR", "Mana Disintegrator", 2.5, 2),
    SlayerItem("SCORCHED_BOOKS", "Scorched Books", 1, 2),
    SlayerItem("CRUDE_GABAGOOL_DISTILLATE", "Gabagool Distillate", 5, 2, amount_by_tier={2: 4, 3: 16, 4: 32}),
    SlayerItem("KELVIN_INVERTER", "Kelvin Inverter", 2.5, 2),
    SlayerItem("SHARD_INFERNO_DEMONLORD", "Inferno Demonlord Shard", 2, 2),
    SlayerItem("SCORCHED_POWER_CRYSTAL", "Scorched Power Crystal", 2.5, 3),
    SlayerItem("ARCHFIEND_DICE", "Archfiend Dice", 1, 3, "auction"),
    SlayerItem("ENCHANTMENT_SMOLDERING;6", "Enchanted Book (Smoldering VI)", 0.25, 3),
    SlayerItem("FINE_OPAL_GEM", "Fine Opal Gemstone", 2.5, 4, amount_by_tier={4: 1.5}),
    _PARAGON_SHARD,
    SlayerItem("ENCHANTMENT_ULTIMATE_REITERATE;1", "Enchanted Book (Duplex I)", 2, 4),
    SlayerItem("RUNE_FIERY_BURST;1", "Fiery Burst Rune I", 0.25, 4, "auction"),
    SlayerItem("HIGH_CLASS_ARCHFIEND_DICE", "High Class Archfiend Dice", 0.25, 4, "auction"),
    SlayerItem("SUBZERO_INVERTER", "Subzero Inverter", 0.1, 4),
    SlayerItem("WILSON_ENGINEERING_PLANS", "Wilson's Engineering Plans", 0.1, 4, "auction"),
    SlayerItem("ENCHANTMENT_SHARPNESS;7", "Enchanted Book (Sharpness VII)", 0.05, 4),
]

_VAMPIRE_ITEMS = [
    SlayerItem(
        "DYE_SANGRIA",
        "Sangria Dye",
        0.02,
        1,
        "auction",
        chance_by_tier={1: 100 / 25_000, 2: 100 / 20_000, 3: 100 / 15_000, 4: 100 / 10_000, 5: 100 / 5_000},
        fixed_required_exp=500_000,
    ),
    SlayerItem("ENCHANTED_BOOK_BUNDLE_QUANTUM", "Enchanted Book Bundle (Quantum III)", 10, 2, "auction"),
    SlayerItem("RUNE_SOULTWIST;1", "Soultwist Rune I", 10, 2, "auction"),
    SlayerItem("BUBBA_BLISTER", "Bubba Blister", 7.5, 2),
    SlayerItem("CHOCOLATE_CHIP", "Fang-tastic Chocolate Chip", 7.5, 2),
    SlayerItem("GUARDIAN_LUCKY_BLOCK", "Guardian Lucky Block", 5, 3),
    SlayerItem("MCGRUBBER_BURGER", "McGrubber's Burger", 2.5, 4, "auction"),
    SlayerItem("UNFANGED_VAMPIRE_PART", "Unfanged Vampire Part", 1, 4, "auction"),
    SlayerItem("ENCHANTED_BOOK_BUNDLE_THE_ONE", "Enchanted Book Bundle (The One)", 1.75, 5, "auction"),
]

ITEM_DATA: dict[SlayerType, list[SlayerItem]] = {
    SlayerType.ZOMBIE: _ZOMBIE_ITEMS,
    SlayerType.SPIDER: _SPIDER_ITEMS,
    SlayerType.WOLF: _WOLF_ITEMS,
    SlayerType.ENDERMAN: _ENDERMAN_ITEMS,
    SlayerType.BLAZE: _BLAZE_ITEMS,
    SlayerType.VAMPIRE: _VAMPIRE_ITEMS,
}


def items_for_tier(slayer: SlayerType, tier: int) -> list[SlayerItem]:
    """Return the items that can drop on this tier."""
    return [item for item in ITEM_DATA[slayer] if item.min_tier <= tier]
