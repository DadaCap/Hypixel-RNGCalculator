"""Magic Find bonuses that count against slayer bosses but are not shown in the /stats menu."""

from dataclasses import dataclass

from ..core.models import SlayerType

MAX_MAGIC_FIND = 500


@dataclass(frozen=True)
class MagicFindBonus:
    """A bonus, with the Magic Find it gives at each allowed level; a yes/no bonus has levels 0 and 1."""

    key: str
    label: str
    magic_find: dict[int, float]
    slayers: tuple[SlayerType, ...] = tuple(SlayerType)
    min_tier: int = 3

    @property
    def is_toggle(self) -> bool:
        return list(self.magic_find) == [0, 1]

    @property
    def levels(self) -> str:
        levels = list(self.magic_find)
        if levels == list(range(len(levels))):
            return f"0 to {levels[-1]}"
        return ", ".join(map(str, levels))

    def applies_to(self, slayer: SlayerType, tier: int) -> bool:
        return slayer in self.slayers and tier >= self.min_tier


def _toggle(magic_find: float) -> dict[int, float]:
    return {0: 0, 1: magic_find}


_SLAYER_LEVELS = {**{level: level for level in range(9)}, 9: 10}
_VAMPIRE_LEVELS = {**{level: level for level in range(5)}, 5: 6}
_FORTUNE_LEVELS = {level: level / 2 for level in range(11)}
_SPIDER, _WOLF = (SlayerType.SPIDER,), (SlayerType.WOLF,)
_VAMPIRE = (SlayerType.VAMPIRE,)
# The Vampire boss is in the Rift, where the other bonuses do not work.
_OUTSIDE_RIFT = tuple(slayer for slayer in SlayerType if slayer is not SlayerType.VAMPIRE)

MAGIC_FIND_BONUSES = (
    MagicFindBonus("slayer_level", "Slayer level for this boss", _SLAYER_LEVELS, _OUTSIDE_RIFT),
    MagicFindBonus("slayer_level", "Slayer level for this boss", _VAMPIRE_LEVELS, _VAMPIRE),
    MagicFindBonus(
        "habanero_tactics",
        "Habanero Tactics level on your slayer weapon, 0 without Smoldering Polarization",
        {0: 0, 4: 4, 5: 5},
        _OUTSIDE_RIFT,
    ),
    MagicFindBonus("wolf_fur_mixin", "Wolf Fur Mixin active", _toggle(5), _OUTSIDE_RIFT),
    MagicFindBonus("pathfinder", "Mayor Aatrox's Pathfinder perk active", _toggle(20), _OUTSIDE_RIFT),
    MagicFindBonus("shuriken", "Boss tagged with an Extremely Real Shuriken", _toggle(5)),
    MagicFindBonus("undead_fortune", "Undead Fortune level (Drowned Shard)", _FORTUNE_LEVELS, (SlayerType.ZOMBIE,)),
    MagicFindBonus("mayfly_stew", "Mayfly Stew eaten (Year of the Witch)", _toggle(1), (SlayerType.ZOMBIE,)),
    MagicFindBonus("void_porridge", "Void Porridge eaten (Year of the Witch)", _toggle(1), (SlayerType.ENDERMAN,)),
    MagicFindBonus(
        "flaming_hot_chilli", "Flaming Hot Chilli eaten (Year of the Witch)", _toggle(1), (SlayerType.BLAZE,)
    ),
    MagicFindBonus("shriveled_bracelet", "Shriveled Bracelet worn", _toggle(5), _SPIDER),
    MagicFindBonus("arthropod_fortune", "Arthropod Fortune level (Black Widow Shard)", _FORTUNE_LEVELS, _SPIDER),
    MagicFindBonus("spider_eye_soup", "Spider Eye Soup eaten (Year of the Witch)", _toggle(1), _SPIDER),
    MagicFindBonus("animal_fortune", "Animal Fortune level (Wild Hog Shard)", _FORTUNE_LEVELS, _WOLF),
    MagicFindBonus(
        "animal_accessory",
        "Animal accessory: 1 Applicant's Statement, 2 Student's Studies, 3 Master's Thesis, 4 PhD's Grimoire",
        {level: level for level in range(5)},
        _WOLF,
    ),
    MagicFindBonus("frogspawn_chowder", "Frogspawn Chowder eaten (Year of the Witch)", _toggle(1), _WOLF),
    MagicFindBonus("arcane_fortune", "Arcane Fortune level (Hideonwall Shard)", _FORTUNE_LEVELS, _WOLF, min_tier=5),
    MagicFindBonus("spellweavers_soup", "Spellweaver's Soup eaten (Year of the Witch)", _toggle(1), _WOLF, min_tier=5),
)


def bonuses_for(slayer: SlayerType, tier: int) -> list[MagicFindBonus]:
    return [bonus for bonus in MAGIC_FIND_BONUSES if bonus.applies_to(slayer, tier)]
