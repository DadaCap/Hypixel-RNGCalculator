from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict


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
