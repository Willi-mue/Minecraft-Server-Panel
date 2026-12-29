# Every 2 s (soon enough for soil just hoed, which can turn back to dirt while dry): forgets cauldrons
# that are gone, the others keep farmland wet like a water block there would (4 blocks around, same height
# and one below). Costs no water.
schedule function rainbarrel:water 2s
execute as @e[type=minecraft:marker, tag=rainbarrel.cauldron] at @s unless block ~ ~ ~ #minecraft:cauldrons run kill @s
execute at @e[type=minecraft:marker, tag=rainbarrel.cauldron] if entity @a[distance=..128] if block ~ ~ ~ minecraft:water_cauldron run fill ~-4 ~-1 ~-4 ~4 ~ ~4 minecraft:farmland[moisture=7] replace minecraft:farmland strict
