# How often a player used each axe: breaking a block counts at once, whatever Unbreaking does
scoreboard objectives add timber.wooden minecraft.used:minecraft.wooden_axe
scoreboard objectives add timber.stone minecraft.used:minecraft.stone_axe
scoreboard objectives add timber.copper minecraft.used:minecraft.copper_axe
scoreboard objectives add timber.iron minecraft.used:minecraft.iron_axe
scoreboard objectives add timber.golden minecraft.used:minecraft.golden_axe
scoreboard objectives add timber.diamond minecraft.used:minecraft.diamond_axe
scoreboard objectives add timber.netherite minecraft.used:minecraft.netherite_axe
# Scratch values, and the age of a stump (ticks)
scoreboard objectives add timber.tmp dummy
schedule function timber:decay 1t
