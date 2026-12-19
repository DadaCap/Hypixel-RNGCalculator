"""Catacombs floors: what the best reward chest of a run contains."""

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import ClassVar

from ..data.catacombs import CHEST_ITEM_IDS, DYE_CHANCES, FLOOR_LOOT, ChestLoot
from .models import MeterDrop
from .probability import proportional_chance
from .setup import MeterSetup, boosted_box_level, option

# Best chest of each floor: Obsidian up to floor 4, Bedrock from floor 5.
_BASE_QUALITY = {
    **{"f1": 300, "f2": 320, "f3": 330, "f4": 330, "f5": 370, "f6": 370, "f7": 370},
    **{"m1": 320, "m2": 340, "m3": 350, "m4": 355, "m5": 405, "m6": 410, "m7": 420},
}
_S_SCORE, _S_PLUS_SCORE = 270, 300
_MAX_SCORE = 323  # 300, Crypts 5, Mimic 2, Paul 10, Reborn 1, Rekindle 5
_S_EFFICIENCY = 0.7
_S_PLUS_QUALITY = 1.05
# An S run only opens the best chest where it is an Obsidian one, or in M7 where a full clear opens every chest.
_S_IS_ENOUGH = ("f1", "f2", "f3", "f4", "m1", "m2", "m3", "m4", "m7")


def _round_half_up(value: float) -> int:
    return math.floor(value + 0.5)


@cache
def _chances_with_multiplier(floor: str, quality: int, boosted: int | None, multiplier: int) -> list[float]:
    """Chance per chest of every loot entry, when the meter multiplies the weight of entry ``boosted``.

    The chest keeps rolling entries it can still afford and has not rolled yet, each one using up quality.
    """
    loot = FLOOR_LOOT[floor]
    weights = [entry.weight * (multiplier if index == boosted else 1) for index, entry in enumerate(loot)]
    chances = [0.0] * len(loot)
    # Rolled entries as a bit mask: [probability, quality left].
    states = {0: [1.0, quality]}
    while states:
        next_states: dict[int, list[float]] = {}
        for rolled, (probability, quality_left) in states.items():
            eligible = [
                index
                for index, entry in enumerate(loot)
                if weights[index] and not rolled >> index & 1 and entry.quality <= quality_left
            ]
            total_weight = sum(weights[index] for index in eligible)
            for index in eligible:
                roll_probability = probability * weights[index] / total_weight
                chances[index] += roll_probability
                state = next_states.setdefault(rolled | 1 << index, [0.0, quality_left - loot[index].quality])
                state[0] += roll_probability
        states = next_states
    return chances


@dataclass(frozen=True)
class CatacombsSetup(MeterSetup):
    """A Catacombs floor, f1 to f7 or m1 to m7 for Master Mode.

    The run is assumed to claim its best chest, the only one the meter acts on. ``score`` is the average Dungeon
    Score: S runs fill the meter at 70%, S+ runs at 100%.
    """

    action: ClassVar[str] = "run"

    floor: str
    score: int = option("Average Dungeon Score", range(_S_SCORE, _MAX_SCORE + 1), default=_S_PLUS_SCORE)
    treasure_accessory: int = option("Treasure accessory: 1 Talisman, 2 Ring, 3 Artifact", range(4), default=0)
    boss_luck: int = option("Bonus of the Boss Luck perk (Undead Essence Shop)", (0, 1, 3, 5, 10), default=0)
    catacombs_box: int = option("Catacombs Box level (Hideongeon Shard)", range(11), default=0)
    echo_of_boxes: int = option("Echo of Boxes level (Cuboa Shard)", range(11), default=0)
    echo_of_echoes: int = option("Echo of Echoes level (Tiamat Shard)", range(11), default=0)

    def __post_init__(self) -> None:
        super().__post_init__()
        if self.floor not in FLOOR_LOOT:
            raise ValueError(f"floor must be one of {', '.join(FLOOR_LOOT)}, got {self.floor}")
        if self.score < _S_PLUS_SCORE and self.floor not in _S_IS_ENOUGH:
            raise ValueError(f"score must be at least {_S_PLUS_SCORE} on {self.floor} to open the Bedrock Chest")

    @property
    def base_exp_per_action(self) -> float:
        return self.score if self.score >= _S_PLUS_SCORE else self.score * _S_EFFICIENCY

    @property
    def chest_quality(self) -> int:
        """Quality the chest spends on its loot; the game applies the accessory and bonuses twice."""
        quality = _BASE_QUALITY[self.floor]
        if self.score >= _S_PLUS_SCORE:
            quality = math.floor(quality * _S_PLUS_QUALITY)
        bonus = self.boss_luck + boosted_box_level(self.catacombs_box, self.echo_of_boxes, self.echo_of_echoes)
        for _ in range(2):
            quality = _round_half_up(quality * (1 + self.treasure_accessory / 100) + bonus)
        return quality

    def drops(self) -> list[MeterDrop]:
        return [
            self._drop(index, entry, entry.required_score)
            for index, entry in enumerate(FLOOR_LOOT[self.floor])
            if entry.required_score is not None
        ]

    def _drop(self, index: int, entry: ChestLoot, required_score: int) -> MeterDrop:
        skyblock_id, market = CHEST_ITEM_IDS[entry.name]
        if entry.name in DYE_CHANCES:
            chance = proportional_chance(DYE_CHANCES[entry.name])
        else:
            chance = self._loot_chance(index)
        return MeterDrop(skyblock_id, entry.name, market, required_score, chance, cost=entry.added_cost)

    def _loot_chance(self, index: int) -> Callable[[float], float]:
        """Exact at multipliers 1, 2 and 3; a parabola through these points in between."""
        quality = self.chest_quality
        at_1 = _chances_with_multiplier(self.floor, quality, None, 1)[index]
        at_2 = _chances_with_multiplier(self.floor, quality, index, 2)[index]
        at_3 = _chances_with_multiplier(self.floor, quality, index, 3)[index]
        bend = (at_3 - 2 * at_2 + at_1) / 2

        def chance(multiplier: float) -> float:
            return at_1 + (multiplier - 1) * (at_2 - at_1) + (multiplier - 1) * (multiplier - 2) * bend

        return chance
