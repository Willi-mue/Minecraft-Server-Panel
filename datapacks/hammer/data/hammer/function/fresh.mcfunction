# As an item: dropped by a block of the list within the last tick. Thrown items have a longer pickup delay.
execute store result score #age hammer.tmp run data get entity @s Age
execute store result score #delay hammer.tmp run data get entity @s PickupDelay
execute unless score #age hammer.tmp matches 0..1 run return fail
execute unless score #delay hammer.tmp matches ..10 run return fail
# More than one obsidian is a broken ender chest
execute if items entity @s contents minecraft:obsidian[minecraft:count~{min: 2}] run return fail
execute if items entity @s contents #hammer:drops run return 1
# One redstone is a broken wire, an ore drops at least four
execute if items entity @s contents minecraft:redstone[minecraft:count~{min: 2}] run return 1
return fail
