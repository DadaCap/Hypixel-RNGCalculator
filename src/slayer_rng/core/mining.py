"""The two mining meters: Crystal Nucleus and Frozen Corpses."""

from dataclasses import dataclass
from typing import ClassVar

from ..data.mining import (
    CORPSE_ITEMS,
    CORPSES,
    FROSTBITTEN_DYE,
    JADE_DYE,
    JADE_DYE_ROLL_CHANCE,
    NUCLEUS_LOOT,
    NUCLEUS_TOTAL_WEIGHT,
    MeterItem,
)
from .models import MeterDrop
from .probability import weighted_rolls_chance
from .setup import MeterSetup, boosted_box_level, option

_NUCLEUS_EXP = 1_000
_NUCLEUS_AVERAGE_ROLLS = 17


def _rolled_drop(
    item: MeterItem, name: str, weight: float, total_weight: float, rolls: float, amount: float = 1
) -> MeterDrop:
    chance = weighted_rolls_chance(weight, total_weight, rolls)
    return MeterDrop(item.skyblock_id, name, item.market_type, item.required_exp, chance, amount)


@dataclass(frozen=True)
class NucleusSetup(MeterSetup):
    """Crystal Nucleus runs; the options add loot rolls to the bundle."""

    action: ClassVar[str] = "bundle"

    miners_blessing: int = option("Miner's Blessing perk (Heart of the Mountain)", (0, 1), default=0)
    high_roller: int = option("High Roller perk (Gemma)", (0, 1), default=0)
    nucleic_veins: int = option("Nucleic Veins % of your Mole pet", range(101), default=0)
    bigger_box: int = option("Bigger Box level (Hideoncave Shard)", range(11), default=0)
    echo_of_boxes: int = option("Echo of Boxes level (Cuboa Shard)", range(11), default=0)
    echo_of_echoes: int = option("Echo of Echoes level (Tiamat Shard)", range(11), default=0)

    @property
    def base_exp_per_action(self) -> float:
        return _NUCLEUS_EXP

    @property
    def average_rolls(self) -> float:
        box_level = boosted_box_level(self.bigger_box, self.echo_of_boxes, self.echo_of_echoes)
        extra_roll_percent = self.nucleic_veins + 5 * box_level
        return _NUCLEUS_AVERAGE_ROLLS + self.miners_blessing + self.high_roller + extra_roll_percent / 100

    def drops(self) -> list[MeterDrop]:
        rolls = self.average_rolls
        return [
            *(
                _rolled_drop(item, name, weight, NUCLEUS_TOTAL_WEIGHT, rolls)
                for name, (item, weight) in NUCLEUS_LOOT.items()
            ),
            _rolled_drop(JADE_DYE, "Jade Dye", JADE_DYE_ROLL_CHANCE, 1, rolls),
        ]


@dataclass(frozen=True)
class CorpseSetup(MeterSetup):
    """Frozen Corpses of one type; the options add a chance for one more loot roll."""

    action: ClassVar[str] = "corpse"

    corpse: str = option("Corpse type", tuple(CORPSES))
    gifts_from_the_departed: int = option(
        "Gifts from the Departed level, plus 1 with a Blue Cheese Goblin Omelette", range(102), default=0
    )
    milestone: int = option("Frozen Corpse Milestone", range(8), default=0)

    @property
    def base_exp_per_action(self) -> float:
        return CORPSES[self.corpse].exp

    @property
    def average_rolls(self) -> float:
        milestone_percent = 10 * (self.milestone >= 3) + 10 * (self.milestone >= 6)
        extra_roll_percent = 0.2 * self.gifts_from_the_departed + milestone_percent
        return CORPSES[self.corpse].average_rolls + extra_roll_percent / 100

    def drops(self) -> list[MeterDrop]:
        corpse = CORPSES[self.corpse]
        rolls = self.average_rolls
        drops = []
        for name, stacks in corpse.loot.items():
            weight = sum(stack_weight for stack_weight, _ in stacks)
            average_amount = sum(stack_weight * amount for stack_weight, amount in stacks) / weight
            drops.append(_rolled_drop(CORPSE_ITEMS[name], name, weight, corpse.total_weight, rolls, average_amount))
        drops.append(_rolled_drop(FROSTBITTEN_DYE, "Frostbitten Dye", corpse.dye_roll_chance, 1, rolls))
        return drops
