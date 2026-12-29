# How often a player used each pickaxe: breaking a block counts at once, whatever Unbreaking does
scoreboard objectives add hammer.iron minecraft.used:minecraft.iron_pickaxe
scoreboard objectives add hammer.diamond minecraft.used:minecraft.diamond_pickaxe
scoreboard objectives add hammer.netherite minecraft.used:minecraft.netherite_pickaxe
# Scratch values
scoreboard objectives add hammer.tmp dummy
scoreboard players set #64 hammer.tmp 64
scoreboard players set #10000 hammer.tmp 10000
