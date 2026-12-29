# In a cauldron in the rain. Lava, powder snow and full ones stay as they are
execute unless block ~ ~ ~ minecraft:cauldron unless block ~ ~ ~ minecraft:water_cauldron[level=1] unless block ~ ~ ~ minecraft:water_cauldron[level=2] run return 0
execute if block ~ ~ ~ minecraft:water_cauldron[level=2] run setblock ~ ~ ~ minecraft:water_cauldron[level=3]
execute if block ~ ~ ~ minecraft:water_cauldron[level=1] run setblock ~ ~ ~ minecraft:water_cauldron[level=2]
execute if block ~ ~ ~ minecraft:cauldron run setblock ~ ~ ~ minecraft:water_cauldron[level=1]
particle minecraft:splash ~ ~0.5 ~ 0.2 0.05 0.2 0 12
playsound minecraft:block.pointed_dripstone.drip_water_into_cauldron block @a ~ ~ ~ 0.8 1
