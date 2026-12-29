# As and at a player. The carrier entity exists only within this function
summon minecraft:item_display ~ ~ ~ {Tags: ["hc.swap"]}
item replace entity @n[type=minecraft:item_display, tag=hc.swap] contents from entity @s weapon.mainhand
item replace entity @s weapon.mainhand from entity @s weapon.offhand
item replace entity @s weapon.offhand from entity @n[type=minecraft:item_display, tag=hc.swap] contents
kill @e[type=minecraft:item_display, tag=hc.swap]
