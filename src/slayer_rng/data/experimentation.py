"""Superpairs rewards of the RNG meter, with the Metaphysical odds shown in its menu (wiki, December 2026)."""

from typing import NamedTuple


class SuperpairsReward(NamedTuple):
    skyblock_id: str
    name: str
    market_type: str
    chance_percent: float
    required_exp: int


SUPERPAIRS_REWARDS = (
    SuperpairsReward("TITANIC_EXP_BOTTLE", "Titanic Experience Bottle", "bazaar", 1.1236, 15_000),
    SuperpairsReward("EXPERIMENT_THE_FISH", "Experiment the Fish", "auction", 1.1236, 50_000),
    SuperpairsReward("METAPHYSICAL_SERUM", "Metaphysical Serum", "bazaar", 1.1236, 50_000),
    SuperpairsReward("ENCHANTMENT_SCAVENGER;5", "Enchanted Book (Scavenger V)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_SHARPNESS;6", "Enchanted Book (Sharpness VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_LIFE_STEAL;4", "Enchanted Book (Life Steal IV)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_POWER;6", "Enchanted Book (Power VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_ENDER_SLAYER;6", "Enchanted Book (Ender Slayer VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_THUNDERBOLT;6", "Enchanted Book (Thunderbolt VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_GROWTH;6", "Enchanted Book (Growth VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_CHANCE;4", "Enchanted Book (Chance IV)", "bazaar", 5.618, 150_000),
    SuperpairsReward(
        "ENCHANTMENT_BLAST_PROTECTION;6", "Enchanted Book (Blast Protection VI)", "bazaar", 5.618, 150_000
    ),
    SuperpairsReward("ENCHANTMENT_RESPITE;3", "Enchanted Book (Respite III)", "bazaar", 5.618, 150_000),
    SuperpairsReward(
        "ENCHANTMENT_PROJECTILE_PROTECTION;6", "Enchanted Book (Projectile Protection VI)", "bazaar", 5.618, 150_000
    ),
    SuperpairsReward("LVL_1_LEGENDARY_GUARDIAN", "Guardian Pet", "skyhelper", 0.027, 150_000),
    SuperpairsReward("ENCHANTMENT_FIRE_PROTECTION;6", "Enchanted Book (Fire Protection VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_ARCANE;6", "Enchanted Book (Woodsplitter VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_GIANT_KILLER;6", "Enchanted Book (Giant Killer VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_SYPHON;4", "Enchanted Book (Drain IV)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_PROTECTION;6", "Enchanted Book (Protection VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("ENCHANTMENT_TITAN_KILLER;6", "Enchanted Book (Titan Killer VI)", "bazaar", 5.618, 150_000),
    SuperpairsReward("PESTHUNTING_GUIDE", "A Beginner's Guide to Pesthunting", "bazaar", 0.027, 500_000),
    SuperpairsReward("SEVERED_PINCER", "Severed Pincer", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_CHANCE;5", "Enchanted Book (Chance V)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_THUNDERLORD;7", "Enchanted Book (Thunderlord VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENSNARED_SNAIL", "Ensnared Snail", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_GIANT_KILLER;7", "Enchanted Book (Giant Killer VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_DRAGON_HUNTER;6", "Enchanted Book (Gravity VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("GOLDEN_BOUNTY", "Golden Bounty", "bazaar", 0.027, 500_000),
    SuperpairsReward("SEVERED_HAND", "Severed Hand", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_CRITICAL;7", "Enchanted Book (Critical VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_SNIPE;4", "Enchanted Book (Snipe IV)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_LIFE_STEAL;5", "Enchanted Book (Life Steal V)", "bazaar", 0.027, 500_000),
    SuperpairsReward("GOLD_BOTTLE_CAP", "Gold Bottle Cap", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_LOOTING;5", "Enchanted Book (Looting V)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_FIRST_STRIKE;5", "Enchanted Book (First Strike V)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_FIRE_PROTECTION;7", "Enchanted Book (Fire Protection VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_THUNDERBOLT;7", "Enchanted Book (Thunderbolt VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_CUBISM;6", "Enchanted Book (Cubism VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_TRIPLE_STRIKE;5", "Enchanted Book (Triple-Strike V)", "bazaar", 0.027, 500_000),
    SuperpairsReward("CHAIN_END_TIMES", "Chain of the End Times", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_SYPHON;5", "Enchanted Book (Drain V)", "bazaar", 0.027, 500_000),
    SuperpairsReward(
        "ENCHANTMENT_BLAST_PROTECTION;7", "Enchanted Book (Blast Protection VII)", "bazaar", 0.027, 500_000
    ),
    SuperpairsReward("ENCHANTMENT_CLEAVE;6", "Enchanted Book (Cleave VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("OCTOPUS_TENDRIL", "Octopus Tendril", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_TITAN_KILLER;7", "Enchanted Book (Titan Killer VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_LUCK;7", "Enchanted Book (Luck VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENDSTONE_IDOL", "End Stone Idol", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_EXECUTE;6", "Enchanted Book (Execute VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_POWER;7", "Enchanted Book (Power VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("TROUBLED_BUBBLE", "Troubled Bubble", "bazaar", 0.027, 500_000),
    SuperpairsReward(
        "ENCHANTMENT_PROJECTILE_PROTECTION;7", "Enchanted Book (Projectile Protection VII)", "bazaar", 0.027, 500_000
    ),
    SuperpairsReward("ENCHANTMENT_GROWTH;7", "Enchanted Book (Growth VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_SHARPNESS;7", "Enchanted Book (Sharpness VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_VENOMOUS;6", "Enchanted Book (Venomous VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_PROTECTION;7", "Enchanted Book (Protection VII)", "bazaar", 0.027, 500_000),
    SuperpairsReward("ENCHANTMENT_PROSECUTE;6", "Enchanted Book (Prosecute VI)", "bazaar", 0.027, 500_000),
    SuperpairsReward("DYE_NADESHIKO", "Nadeshiko Dye", "auction", 0.012, 2_500_000),
)
