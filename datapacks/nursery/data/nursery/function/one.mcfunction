$execute store success score #ok nursery.tmp run setblock ~ ~ ~ $(id)
execute if score #ok nursery.tmp matches 0 run return fail
item modify entity @s contents nursery:minus_one
playsound minecraft:block.grass.place block @a ~ ~ ~ 0.8 1.1
particle minecraft:happy_villager ~ ~0.4 ~ 0.3 0.3 0.3 0.3 6
return 1
