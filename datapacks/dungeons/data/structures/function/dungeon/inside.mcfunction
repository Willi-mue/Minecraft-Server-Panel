# As a player in a dungeon, once a second: slow digging, and the curse without the right armour
advancement revoke @s only structures:dungeon/inside
# Dungeons from before the bedrock shell: their reinforced deepslate can be mined from outside
execute at @s run fill ~-20 ~-4 ~-20 ~20 ~14 ~20 minecraft:bedrock replace minecraft:reinforced_deepslate
execute if entity @s[gamemode=creative] run return 0
execute if entity @s[gamemode=spectator] run return 0
execute if predicate structures:dungeon/in_normal unless predicate structures:dungeon/ready_normal run function structures:dungeon/curse {armor:"mindestens 3 Teile Eisenrüstung"}
execute if predicate structures:dungeon/in_hard unless predicate structures:dungeon/ready_hard run function structures:dungeon/curse {armor:"mindestens 3 Teile Diamantrüstung"}
execute if predicate structures:dungeon/in_hardcore unless predicate structures:dungeon/ready_hardcore run function structures:dungeon/curse {armor:"mindestens 3 Teile verzauberte Netheritrüstung"}
# Mining fatigue also slows attacks by 10 % per level. Haste gives that back and hardly helps the digging
execute if predicate structures:dungeon/in_hardcore run effect give @s minecraft:haste 6 3 true
execute if predicate structures:dungeon/in_hardcore run return run effect give @s minecraft:mining_fatigue 6 2 true
effect give @s minecraft:haste 6 2 true
effect give @s minecraft:mining_fatigue 6 1 true
