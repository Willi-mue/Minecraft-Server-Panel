# At a Baumschule: up to two piles of saplings each plant one (random ones, so that no pile blocks the others)
execute as @e[type=minecraft:item, distance=..12] if items entity @s contents #minecraft:saplings at @s run function nursery:ready
execute as @e[type=minecraft:item, tag=nursery.ready, sort=random, limit=2] at @s run function nursery:pile
tag @e[type=minecraft:item, tag=nursery.ready] remove nursery.ready
