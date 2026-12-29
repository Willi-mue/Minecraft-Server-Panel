# As and at a falling entity: 3 by 3 blocks, far enough down for its next steps (at most 3.9 blocks a tick)
execute align xyz run function scarecrow:layer
execute align xyz positioned ~ ~-1 ~ run function scarecrow:layer
execute align xyz positioned ~ ~-2 ~ run function scarecrow:layer
execute if predicate scarecrow:falling_fast align xyz positioned ~ ~-3 ~ run function scarecrow:layer
execute if predicate scarecrow:falling_fast align xyz positioned ~ ~-4 ~ run function scarecrow:layer
execute if predicate scarecrow:falling_fast align xyz positioned ~ ~-5 ~ run function scarecrow:layer
execute if predicate scarecrow:falling_fast align xyz positioned ~ ~-6 ~ run function scarecrow:layer
scoreboard players set @e[type=minecraft:marker, tag=scarecrow.soil, distance=..8] scarecrow.soft 3
