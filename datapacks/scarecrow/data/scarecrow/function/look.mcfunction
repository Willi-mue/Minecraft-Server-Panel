# Once a second: which armor stands are scarecrows
execute as @e[type=minecraft:armor_stand, tag=!scarecrow.on] if items entity @s armor.head minecraft:carved_pumpkin at @s run function scarecrow:on
execute as @e[type=minecraft:armor_stand, tag=scarecrow.on] unless items entity @s armor.head minecraft:carved_pumpkin run tag @s remove scarecrow.on
schedule function scarecrow:look 1s
