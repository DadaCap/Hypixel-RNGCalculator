import math
from collections.abc import Callable
from dataclasses import dataclass, field
from enum import Enum


@dataclass(frozen=True)
class MeterDrop:
    """A drop that can be selected on an RNG meter, for one player setup.

    chance: drop chance per action (kill, run, corpse...) for a given meter multiplier; 1 means not selected.
        It may exceed 1 before capping.
    cost: coins paid to claim the drop.
    """

    skyblock_id: str
    name: str
    market_type: str
    required_exp: float
    chance: Callable[[float], float]
    amount: float = 1
    cost: float = 0


class SlayerType(Enum):
    ZOMBIE = "zombie"
    SPIDER = "spider"
    WOLF = "wolf"
    ENDERMAN = "enderman"
    BLAZE = "blaze"
    VAMPIRE = "vampire"


@dataclass(frozen=True)
class SlayerItem:
    """A drop of a slayer boss that can be selected on its RNG meter.

    Set ``chance_by_tier`` or ``amount_by_tier`` when the value is not the same on every tier.
    """

    skyblock_id: str
    name: str
    chance_percent: float
    min_tier: int
    market_type: str = "bazaar"
    chance_by_tier: dict[int, float] = field(default_factory=dict)
    amount_by_tier: dict[int, float] = field(default_factory=dict)
    fixed_required_exp: int | None = None

    def required_exp(self, completed_tier: int, factor: int = 500) -> int:
        """Meter EXP for a guaranteed drop, given the highest tier the player has completed.

        factor: 500, or 225 for the Vampire meter.
        """
        if self.fixed_required_exp is not None:
            return self.fixed_required_exp
        completed_chances = [chance for tier, chance in self.chance_by_tier.items() if tier <= completed_tier]
        highest_percent = max(completed_chances, default=self.chance_percent)
        return math.floor(100 * factor / highest_percent)

    def base_chance(self, tier: int) -> float:
        """Drop chance per kill as a fraction, before Magic Find and the meter."""
        if tier < self.min_tier:
            return 0.0
        return self.chance_by_tier.get(tier, self.chance_percent) / 100

    def amount(self, tier: int) -> float:
        return self.amount_by_tier.get(tier, 1)
