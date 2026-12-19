from dataclasses import dataclass

from .models import SlayerType

SLAYER_EXP_BY_TIER = {3: 100, 4: 500, 5: 1_500}
MAX_SHARD_LEVEL = 10
FORTUNE_MAGIC_FIND_PER_LEVEL = 0.5


@dataclass(frozen=True)
class SlayerSetup:
    """What the player farms and the bonuses they have.

    tier: boss tier, III to V; lower tiers do not fill the RNG meter.
    magic_find: your total against this boss, without the Fortune shard below.
    pity_level: Pity attribute (Daemon Shard), +1% meter EXP per level.
    fortune_level: Arthropod Fortune (Black Widow Shard) for spiders or Animal Fortune
        (Wild Hog Shard) for wolves, +0.5 Magic Find per level.
    highest_tier: highest tier ever completed, which sets the required EXP; defaults to ``tier``.
    """

    slayer: SlayerType
    tier: int
    magic_find: float = 0
    pity_level: int = 0
    fortune_level: int = 0
    highest_tier: int | None = None

    def __post_init__(self) -> None:
        if self.tier not in SLAYER_EXP_BY_TIER:
            raise ValueError(f"tier must be one of {list(SLAYER_EXP_BY_TIER)}, got {self.tier}")
        if self.highest_tier is not None and not self.tier <= self.highest_tier <= max(SLAYER_EXP_BY_TIER):
            raise ValueError(f"highest_tier must be between the tier and 5, got {self.highest_tier}")
        if not 0 <= self.magic_find < float("inf"):
            raise ValueError(f"magic_find must be 0 or more, got {self.magic_find}")
        for name in ("pity_level", "fortune_level"):
            if getattr(self, name) not in range(MAX_SHARD_LEVEL + 1):
                raise ValueError(f"{name} must be between 0 and {MAX_SHARD_LEVEL}, got {getattr(self, name)}")

    @property
    def exp_per_kill(self) -> float:
        return SLAYER_EXP_BY_TIER[self.tier] * (100 + self.pity_level) / 100

    @property
    def total_magic_find(self) -> float:
        return self.magic_find + self.fortune_level * FORTUNE_MAGIC_FIND_PER_LEVEL

    @property
    def completed_tier(self) -> int:
        return self.tier if self.highest_tier is None else self.highest_tier
