"""What the player farms and the bonuses they have; one setup class per kind of RNG meter."""

from abc import ABC, abstractmethod
from collections.abc import Sequence
from dataclasses import dataclass, field, fields
from typing import Any, ClassVar

from ..data.items import items_for_tier
from ..data.magic_find import MAX_MAGIC_FIND, bonuses_for
from .models import MeterDrop, SlayerType
from .probability import magic_find_chance, proportional_chance

SLAYER_EXP_BY_TIER = {
    SlayerType.ZOMBIE: {3: 100, 4: 500, 5: 1_500},
    SlayerType.SPIDER: {3: 100, 4: 500, 5: 1_500},
    SlayerType.WOLF: {3: 100, 4: 500, 5: 1_500},
    SlayerType.ENDERMAN: {3: 100, 4: 500},
    SlayerType.BLAZE: {3: 100, 4: 500},
    SlayerType.VAMPIRE: {3: 60, 4: 120, 5: 150},
}
_VAMPIRE_REQUIRED_EXP_FACTOR = 225
MAX_PITY_LEVEL = 10


def option(label: str, levels: Sequence[Any], **field_options: Any) -> Any:
    """A setup field the player chooses among ``levels``; (0, 1) means no or yes."""
    return field(metadata={"label": label, "levels": levels}, **field_options)


def describe_levels(levels: Sequence[Any]) -> str:
    if isinstance(levels, range):
        return f"{levels[0]} to {levels[-1]}"
    return ", ".join(map(str, levels))


@dataclass(frozen=True)
class MeterSetup(ABC):
    """Common part of every setup.

    action: what fills the meter once, such as a boss or a run.
    pity_level: Pity attribute (Daemon Shard), +1% meter EXP per level.
    """

    action: ClassVar[str]

    pity_level: int = option("Pity level, from Daemon Shards", range(MAX_PITY_LEVEL + 1), default=0, kw_only=True)

    def __post_init__(self) -> None:
        for setup_field in fields(self):
            levels = setup_field.metadata.get("levels")
            value = getattr(self, setup_field.name)
            if levels is not None and value not in levels:
                allowed = (
                    f"between {levels[0]} and {levels[-1]}"
                    if isinstance(levels, range)
                    else f"one of {describe_levels(levels)}"
                )
                raise ValueError(f"{setup_field.name} must be {allowed}, got {value}")

    @property
    @abstractmethod
    def base_exp_per_action(self) -> float:
        """Meter EXP per action before Pity."""

    @property
    def exp_per_action(self) -> float:
        return self.base_exp_per_action * (100 + self.pity_level) / 100

    @abstractmethod
    def drops(self) -> list[MeterDrop]:
        """The items this setup can get and select on the meter."""


def boosted_box_level(level: int, echo_of_boxes: int, echo_of_echoes: int) -> float:
    """Level of a "Box" attribute after Echo of Boxes (+2% per level), itself raised by Echo of Echoes (+5%)."""
    return level * (1 + echo_of_boxes * 0.02 * (1 + echo_of_echoes * 0.05))


@dataclass(frozen=True)
class SlayerSetup(MeterSetup):
    """A slayer boss.

    tier: boss tier; tiers I and II do not fill the RNG meter.
    base_magic_find: the Magic Find shown in the /stats menu.
    magic_find_bonuses: level by key of the bonuses missing from that menu, see MAGIC_FIND_BONUSES.
    highest_tier: highest tier ever completed, which sets the required EXP; defaults to ``tier``.
    """

    action: ClassVar[str] = "boss"

    slayer: SlayerType
    tier: int
    base_magic_find: float = 0
    magic_find_bonuses: dict[str, int] = field(default_factory=dict)
    highest_tier: int | None = None

    def __post_init__(self) -> None:
        super().__post_init__()
        tiers = list(SLAYER_EXP_BY_TIER[self.slayer])
        if self.tier not in tiers:
            raise ValueError(f"tier must be one of {tiers}, got {self.tier}")
        if self.highest_tier is not None and not self.tier <= self.highest_tier <= max(tiers):
            raise ValueError(f"highest_tier must be between the tier and {max(tiers)}, got {self.highest_tier}")
        if not 0 <= self.base_magic_find <= MAX_MAGIC_FIND:
            raise ValueError(f"base_magic_find must be between 0 and {MAX_MAGIC_FIND}, got {self.base_magic_find}")
        self._check_bonuses()

    def _check_bonuses(self) -> None:
        bonuses = {bonus.key: bonus for bonus in bonuses_for(self.slayer, self.tier)}
        for key, level in self.magic_find_bonuses.items():
            if key not in bonuses:
                raise ValueError(f"{key} must be a bonus that applies to {self.slayer.value} tier {self.tier}")
            if level not in bonuses[key].magic_find:
                raise ValueError(f"{key} must be {bonuses[key].levels}, got {level}")

    @property
    def base_exp_per_action(self) -> float:
        return SLAYER_EXP_BY_TIER[self.slayer][self.tier]

    @property
    def final_magic_find(self) -> float:
        """Menu Magic Find plus every conditional bonus, up to the stat cap."""
        conditional = sum(
            bonus.magic_find[self.magic_find_bonuses.get(bonus.key, 0)] for bonus in bonuses_for(self.slayer, self.tier)
        )
        return min(MAX_MAGIC_FIND, self.base_magic_find + conditional)

    @property
    def completed_tier(self) -> int:
        return self.tier if self.highest_tier is None else self.highest_tier

    def drops(self) -> list[MeterDrop]:
        """See MeterSetup.

        Unconfirmed: the wiki marks the formula that multiplies Magic Find and the meter bonus as "Confirm".
        """
        factor = {"factor": _VAMPIRE_REQUIRED_EXP_FACTOR} if self.slayer is SlayerType.VAMPIRE else {}
        return [
            MeterDrop(
                item.skyblock_id,
                item.name,
                item.market_type,
                item.required_exp(self.completed_tier, **factor),
                proportional_chance(magic_find_chance(item.base_chance(self.tier), self.final_magic_find)),
                item.amount(self.tier),
            )
            for item in items_for_tier(self.slayer, self.tier)
        ]
