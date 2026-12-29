# As the player, every tick while the wand is "used" (its consumable never finishes): one click = one
# row, so only the first tick of a click counts
advancement revoke @s only wand:use
execute store result score #now wand.tmp run time query gametime
scoreboard players operation #since wand.tmp = #now wand.tmp
scoreboard players operation #since wand.tmp -= @s wand.last
scoreboard players operation @s wand.last = #now wand.tmp
execute if score #since wand.tmp matches 0..1 run return 0
execute unless entity @s[gamemode=survival] unless entity @s[gamemode=creative] run return 0
execute store result score #steps wand.tmp run attribute @s minecraft:block_interaction_range get 50
scoreboard players add #steps wand.tmp 12
execute at @s anchored eyes positioned ^ ^ ^ run function wand:ray
