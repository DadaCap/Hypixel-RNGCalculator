from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List


class SlayerType(Enum):
    SPIDER = "spider"
    WOLF = "wolf"


@dataclass(frozen=True)
class SlayerItem:
    skyblock_id: str
    name: str
    base_chance: float
    required_exp: float
    amount: float
    min_tier: int
    market_type: str = "bazaar"
    pool: str = ""
    amount_by_tier: Dict[int, float] = field(default_factory=dict)


_SPIDER_ITEMS: List[SlayerItem] = [
    SlayerItem("DYE_BRICK_RED", "Brick Red Dye", 0.0004 / 100, 75_000_000, 1, 1, "auction", pool="separate"),
    SlayerItem(
        "TOXIC_ARROW_POISON", "Toxic Arrow Poison", 15.2542 / 100, 3_277, 64, 1, "bazaar", pool="main",
        amount_by_tier={1: 6, 2: 7, 3: 24, 4: 40, 5: 64},
    ),
    SlayerItem("RUNE_BITE;1", "Bite Rune I", 6.5292 / 100, 7_657, 1, 2, "auction", pool="extra"),
    SlayerItem("RUNE_DARKNESS_WITHIN;1", "Darkness Within Rune I", 0.6629 / 100, 75_430, 1, 4, "auction", pool="extra"),
    SlayerItem("SHARD_PRIMORDIAL", "Primordial Shard", 0.7066 / 100, 70_765, 1, 5, "bazaar", pool="main"),
    SlayerItem("SPIDER_CATALYST", "Spider Catalyst", 2.0619 / 100, 24_250, 1, 2, "bazaar", pool="main"),
    SlayerItem("ENCHANTMENT_BANE_OF_ARTHROPODS;6", "Enchanted Book (Bane of Arthropods VI)", 0.4157 / 100, 120_269, 1, 3, "bazaar", pool="main"),
    SlayerItem("TARANTULA_CATALYST", "Tarantula Catalyst", 0.4239 / 100, 117_941, 1, 3, "bazaar", pool="main"),
    SlayerItem("FLY_SWATTER", "Fly Swatter", 0.212 / 100, 235_883, 1, 3, "bazaar", pool="main"),
    SlayerItem("SHARD_PARAGON", "Paragon Shard", 0.25 / 100, 250_000, 1, 4, "bazaar", pool="separate"),
    SlayerItem("VIAL_OF_VENOM", "Vial of Venom", 0.1413 / 100, 353_825, 1, 4, "bazaar", pool="main"),
    SlayerItem("TARANTULA_TALISMAN", "Tarantula Talisman", 0.212 / 100, 235_883, 1, 3, "auction", pool="main"),
    SlayerItem("DIGESTED_MOSQUITO", "Digested Mosquito", 0.0707 / 100, 707_650, 1, 4, "auction", pool="main"),
    SlayerItem("TARANTULA_SILK", "Tarantula Silk", 14.1313 / 100, 3_538, 1, 5, "bazaar", pool="main"),
    SlayerItem("SHRIVELED_WASP", "Shriveled Wasp", 0.1413 / 100, 353_825, 1, 5, "auction", pool="main"),
    SlayerItem("ENSNARED_SNAIL", "Ensnared Snail", 0.0424 / 100, 1_179_416, 1, 5, "bazaar", pool="main"),
    SlayerItem("PRIMORDIAL_EYE", "Primordial Eye", 0.0141 / 100, 3_538_250, 1, 5, "auction", pool="main"),
]

_WOLF_ITEMS: List[SlayerItem] = [
    SlayerItem(
        "HAMSTER_WHEEL", "Hamster Wheel", 16.6667 / 100, 3_000, 4.5, 2, "bazaar", pool="main",
        amount_by_tier={2: 1, 3: 3, 4: 4.5},
    ),
    SlayerItem("RUNE_SPIRIT;1", "Spirit Rune I", 6.3154 / 100, 7_917, 1, 2, "auction", pool="extra"),
    SlayerItem("ENCHANTMENT_CRITICAL;6", "Enchanted Book (Critical VI)", 0.8112 / 100, 61_634, 1, 3, "bazaar", pool="main"),
    SlayerItem("FURBALL", "Furball", 1.632 / 100, 30_637, 1, 3, "bazaar", pool="main"),
    SlayerItem("RED_CLAW_EGG", "Red Claw Egg", 0.1217 / 100, 410_900, 1, 3, "auction", pool="main"),
    SlayerItem("SHARD_PARAGON", "Paragon Shard", 0.25 / 100, 250_000, 1, 4, "bazaar", pool="separate"),
    SlayerItem("RUNE_COUTURE;1", "Couture Rune I", 0.2274 / 100, 219_833, 1, 4, "auction", pool="extra"),
    SlayerItem("OVERFLUX_CAPACITOR", "Overflux Capacitor", 0.0406 / 100, 1_232_700, 1, 4, "auction", pool="main"),
    SlayerItem("GRIZZLY_BAIT", "Grizzly Salmon", 0.0568 / 100, 880_500, 1, 4, "auction", pool="main"),
    SlayerItem("DYE_CELESTE", "Celeste Dye", 0.0002 / 100, 75_000_000, 1, 1, "auction", pool="separate"),
]

ITEM_DATA: Dict[SlayerType, List[SlayerItem]] = {
    SlayerType.SPIDER: _SPIDER_ITEMS,
    SlayerType.WOLF: _WOLF_ITEMS,
}
