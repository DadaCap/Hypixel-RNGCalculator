import math
from dataclasses import dataclass, field
from enum import Enum

_REQUIRED_EXP_FACTOR = 500


class SlayerType(Enum):
    SPIDER = "spider"
    WOLF = "wolf"


@dataclass(frozen=True)
class SlayerItem:
    """A drop that can be selected on the RNG meter.

    Set ``chance_by_tier`` or ``amount_by_tier`` when the value is not the same on every tier.
    """

    skyblock_id: str
    name: str
    chance_percent: float
    min_tier: int
    market_type: str = "bazaar"
    chance_by_tier: dict[int, float] = field(default_factory=dict)
    amount_by_tier: dict[int, int] = field(default_factory=dict)
    fixed_required_exp: int | None = None

    def required_exp(self, completed_tier: int) -> int:
        """Meter EXP for a guaranteed drop, given the highest tier the player has completed."""
        if self.fixed_required_exp is not None:
            return self.fixed_required_exp
        completed_chances = [chance for tier, chance in self.chance_by_tier.items() if tier <= completed_tier]
        highest_percent = max(completed_chances, default=self.chance_percent)
        return math.floor(100 * _REQUIRED_EXP_FACTOR / highest_percent)

    def base_chance(self, tier: int) -> float:
        """Drop chance per kill as a fraction, before Magic Find and the meter."""
        if tier < self.min_tier:
            return 0.0
        return self.chance_by_tier.get(tier, self.chance_percent) / 100

    def amount(self, tier: int) -> int:
        return self.amount_by_tier.get(tier, 1)
