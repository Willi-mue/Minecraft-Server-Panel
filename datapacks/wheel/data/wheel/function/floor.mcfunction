# As and at a player: hurts on the ground, but not in the air, in water or on something safe
execute unless predicate wheel:on_ground run return 0
execute if block ~ ~ ~ #wheel:safe_floor run return 0
execute if block ~ ~-0.5 ~ #wheel:safe_floor run return 0
damage @s 1 minecraft:hot_floor
particle minecraft:lava ~ ~ ~ 0.3 0 0.3 0 5
