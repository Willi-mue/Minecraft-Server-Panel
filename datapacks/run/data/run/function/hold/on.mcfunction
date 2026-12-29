# As a player: cannot jump, build or hit; hold/keep stops walking (a movement_speed of 0 would halve the field of view)
tag @s add run.held
execute store result score @s run.x run data get entity @s Pos[0] 100
execute store result score @s run.z run data get entity @s Pos[2] 100
# From older versions of this pack
attribute @s minecraft:movement_speed modifier remove run:hold
attribute @s minecraft:jump_strength modifier add run:hold -1 add_multiplied_total
attribute @s minecraft:block_interaction_range modifier add run:hold -1 add_multiplied_total
attribute @s minecraft:entity_interaction_range modifier add run:hold -1 add_multiplied_total
