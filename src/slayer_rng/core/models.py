from dataclasses import dataclass, field
from enum import Enum


class SlayerType(Enum):
    SPIDER = "spider"
    WOLF = "wolf"


@dataclass(frozen=True)
class SlayerItem:
    """A drop that can be selected on the RNG meter."""

    skyblock_id: str
    name: str
    base_chance: float
    required_exp: float
    amount: float
    min_tier: int
    market_type: str = "bazaar"
    pool: str = ""
    amount_by_tier: dict[int, float] = field(default_factory=dict)
