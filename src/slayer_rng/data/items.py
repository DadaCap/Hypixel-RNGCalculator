"""Selectable drops of each slayer boss, as listed on the wiki for SkyBlock 0.27.3."""

from ..core.models import MIN_METER_TIER, SLAYER_EXP_BY_TIER, SlayerItem, SlayerType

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

ITEM_DATA: dict[SlayerType, list[SlayerItem]] = {
    SlayerType.SPIDER: _SPIDER_ITEMS,
    SlayerType.WOLF: _WOLF_ITEMS,
}


def items_for_tier(slayer: SlayerType, tier: int) -> list[SlayerItem]:
    """Return the items that can drop on this tier; only tiers III and up fill the meter."""
    if tier not in SLAYER_EXP_BY_TIER or tier < MIN_METER_TIER:
        raise ValueError(f"tier must be between {MIN_METER_TIER} and {max(SLAYER_EXP_BY_TIER)}, got {tier}")
    return [item for item in ITEM_DATA[slayer] if item.min_tier <= tier]
