execute unless entity @s[tag=run.held] run return 0
tag @s remove run.held
scoreboard players reset @s run.x
# From older versions of this pack
attribute @s minecraft:movement_speed modifier remove run:hold
attribute @s minecraft:jump_strength modifier remove run:hold
attribute @s minecraft:block_interaction_range modifier remove run:hold
attribute @s minecraft:entity_interaction_range modifier remove run:hold
title @s actionbar ""
title @s clear
