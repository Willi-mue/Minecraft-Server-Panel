# On a slab, chest, ...: the block above is where one stands
execute if score #down wheel.tmp matches 0 unless block ~ ~ ~ #wheel:free if block ~ ~1 ~ #wheel:free positioned ~ ~1 ~ run return run function wheel:scatter_all
# Jumping: down to the ground
scoreboard players add #down wheel.tmp 1
execute if score #down wheel.tmp matches ..6 if block ~ ~-1 ~ #wheel:free positioned ~ ~-1 ~ run return run function wheel:scatter_from
execute if block ~ ~ ~ #wheel:free unless block ~ ~-1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:bad_ground run function wheel:scatter_all
