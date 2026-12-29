execute if block ~ ~ ~ #minecraft:crops if block ~ ~-1 ~ minecraft:dirt_path align xyz positioned ~0.5 ~-1 ~0.5 unless entity @e[type=minecraft:marker, tag=scarecrow.soil, distance=..0.1] run return run function scarecrow:uproot
scoreboard players remove @s scarecrow.tmp 1
execute if score @s scarecrow.tmp matches 1.. positioned ^ ^ ^0.05 run function scarecrow:ray
