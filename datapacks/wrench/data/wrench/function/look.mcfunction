# First block in the line of sight within reach: aim 1 = cover it, 0 = turn it
$scoreboard players set #aim wrench.tmp $(aim)
execute store result score #steps wrench.tmp run attribute @s minecraft:block_interaction_range get 20
execute at @s anchored eyes positioned ^ ^ ^ run function wrench:ray
