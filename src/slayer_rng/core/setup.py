from dataclasses import dataclass, field

from ..data.magic_find import MAX_MAGIC_FIND, bonuses_for
from .models import SlayerType

SLAYER_EXP_BY_TIER = {3: 100, 4: 500, 5: 1_500}
MAX_PITY_LEVEL = 10


@dataclass(frozen=True)
class SlayerSetup:
    """What the player farms and the bonuses they have.

    tier: boss tier, III to V; lower tiers do not fill the RNG meter.
    base_magic_find: the Magic Find shown in the /stats menu.
    magic_find_bonuses: level by key of the bonuses missing from that menu, see MAGIC_FIND_BONUSES.
    pity_level: Pity attribute (Daemon Shard), +1% meter EXP per level.
    highest_tier: highest tier ever completed, which sets the required EXP; defaults to ``tier``.
    """

    slayer: SlayerType
    tier: int
    base_magic_find: float = 0
    magic_find_bonuses: dict[str, int] = field(default_factory=dict)
    pity_level: int = 0
    highest_tier: int | None = None

    def __post_init__(self) -> None:
        if self.tier not in SLAYER_EXP_BY_TIER:
            raise ValueError(f"tier must be one of {list(SLAYER_EXP_BY_TIER)}, got {self.tier}")
        if self.highest_tier is not None and not self.tier <= self.highest_tier <= max(SLAYER_EXP_BY_TIER):
            raise ValueError(f"highest_tier must be between the tier and 5, got {self.highest_tier}")
        if not 0 <= self.base_magic_find <= MAX_MAGIC_FIND:
            raise ValueError(f"base_magic_find must be between 0 and {MAX_MAGIC_FIND}, got {self.base_magic_find}")
        if self.pity_level not in range(MAX_PITY_LEVEL + 1):
            raise ValueError(f"pity_level must be between 0 and {MAX_PITY_LEVEL}, got {self.pity_level}")
        self._check_bonuses()

    def _check_bonuses(self) -> None:
        bonuses = {bonus.key: bonus for bonus in bonuses_for(self.slayer, self.tier)}
        for key, level in self.magic_find_bonuses.items():
            if key not in bonuses:
                raise ValueError(f"{key} must be a bonus that applies to {self.slayer.value} tier {self.tier}")
            if level not in bonuses[key].magic_find:
                raise ValueError(f"{key} must be {bonuses[key].levels}, got {level}")

    @property
    def exp_per_kill(self) -> float:
        return SLAYER_EXP_BY_TIER[self.tier] * (100 + self.pity_level) / 100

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
