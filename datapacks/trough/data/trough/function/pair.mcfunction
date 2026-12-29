# As a ready animal: with a partner as near as the game wants it (8 blocks), both eat.
# Asked here, not before the call: "execute as" checks its conditions for all animals before the first one eats.
execute if score #fed trough.tmp matches 1 run return 0
tag @s add trough.self
execute as @e[tag=trough.ready, tag=!trough.self, distance=..8, sort=nearest, limit=1] run function trough:eat
tag @s remove trough.self
execute if score #fed trough.tmp matches 1 run function trough:eat
