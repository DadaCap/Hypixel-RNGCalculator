"""Superpairs games at the Experimentation Table."""

from dataclasses import dataclass, field
from typing import ClassVar

from ..data.experimentation import SUPERPAIRS_REWARDS
from .models import MeterDrop
from .probability import proportional_chance
from .setup import MeterSetup, option

_ENCHANTING_EXP_PER_METER_EXP = 1_000
# The completion reward alone, and a sanity limit.
_MIN_ENCHANTING_EXP, _MAX_ENCHANTING_EXP = 400_000, 40_000_000
_ULTRA_RARE_PERCENT = 0.027
_GUARDIAN_PET_BONUS = 0.07
_COLLECTION_BONUS = 0.15


@dataclass(frozen=True)
class ExperimentationSetup(MeterSetup):
    """Metaphysical Superpairs, the only stake whose odds are known.

    enchanting_exp: Enchanting XP gained per game, Wisdom included; 0.1% of it goes to the meter.

    Unconfirmed: the menu odds are taken as the chance per game, and the two ultra-rare bonuses as additive.
    """

    action: ClassVar[str] = "game"

    enchanting_exp: float = field(metadata={"label": "Enchanting XP gained per Metaphysical Superpairs"})
    guardian_pet: int = option("Mythic Guardian pet active", (0, 1), default=0)
    enderman_collection: int = option("Enderman Slayer level 8 reached", (0, 1), default=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if not _MIN_ENCHANTING_EXP <= self.enchanting_exp <= _MAX_ENCHANTING_EXP:
            raise ValueError(
                f"enchanting_exp must be between {_MIN_ENCHANTING_EXP} and {_MAX_ENCHANTING_EXP}, "
                f"got {self.enchanting_exp}"
            )

    @property
    def base_exp_per_action(self) -> float:
        return self.enchanting_exp / _ENCHANTING_EXP_PER_METER_EXP

    def drops(self) -> list[MeterDrop]:
        ultra_rare_bonus = 1 + _GUARDIAN_PET_BONUS * self.guardian_pet + _COLLECTION_BONUS * self.enderman_collection
        return [
            MeterDrop(
                reward.skyblock_id,
                reward.name,
                reward.market_type,
                reward.required_exp,
                proportional_chance(
                    reward.chance_percent
                    / 100
                    * (ultra_rare_bonus if reward.chance_percent == _ULTRA_RARE_PERCENT else 1)
                ),
            )
            for reward in SUPERPAIRS_REWARDS
        ]
