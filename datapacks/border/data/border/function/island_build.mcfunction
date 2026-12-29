# At the middle of the start, on top of the ground or water
scoreboard players set #island border.tmp 0
fill ~-4 ~-2 ~-4 ~3 ~-2 ~3 minecraft:dirt
fill ~-4 ~-1 ~-4 ~3 ~-1 ~3 minecraft:grass_block
fill ~-4 ~ ~-4 ~3 ~7 ~3 minecraft:air
place feature minecraft:oak ~2 ~ ~2
place feature minecraft:oak ~-3 ~ ~-3
execute as @a[distance=..64, gamemode=!spectator] run tp @s ~ ~ ~
