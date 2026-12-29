$execute store success score #ok nursery.tmp run fill ~ ~ ~ ~1 ~ ~1 $(id)
execute if score #ok nursery.tmp matches 0 run return fail
item modify entity @s contents nursery:minus_four
playsound minecraft:block.grass.place block @a ~ ~ ~ 0.8 1.1
particle minecraft:happy_villager ~0.5 ~0.4 ~0.5 0.6 0.3 0.6 0.3 6
return 1
