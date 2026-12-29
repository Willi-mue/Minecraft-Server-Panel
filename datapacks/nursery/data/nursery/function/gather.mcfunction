# Dark and pale oaks only grow from four saplings: bring the piles of this kind together, the game merges them
execute if items entity @s contents minecraft:dark_oak_sapling as @e[type=minecraft:item, tag=nursery.ready, distance=0.01..] if items entity @s contents minecraft:dark_oak_sapling run tp @s ~ ~ ~
execute if items entity @s contents minecraft:pale_oak_sapling as @e[type=minecraft:item, tag=nursery.ready, distance=0.01..] if items entity @s contents minecraft:pale_oak_sapling run tp @s ~ ~ ~
