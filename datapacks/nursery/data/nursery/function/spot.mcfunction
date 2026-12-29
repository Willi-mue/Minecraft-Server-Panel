# As the pile, at a free place: is it in range and far enough from other trees?
execute unless entity @e[type=minecraft:block_display, tag=nursery.block, distance=..12.5] run return fail
execute if function nursery:trees run return fail
execute if score #four nursery.tmp matches 0 run return run function nursery:one with entity @s Item
execute unless function nursery:square run return fail
return run function nursery:four with entity @s Item
