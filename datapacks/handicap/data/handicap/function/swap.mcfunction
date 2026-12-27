# As and at a player. The carrier entity exists only within this function
summon minecraft:item_display ~ ~ ~ {Tags: ["hc.swap"]}
$item replace entity @n[type=minecraft:item_display, tag=hc.swap] contents from entity @s container.$(a)
$item replace entity @s container.$(a) from entity @s container.$(b)
$item replace entity @s container.$(b) from entity @n[type=minecraft:item_display, tag=hc.swap] contents
kill @e[type=minecraft:item_display, tag=hc.swap]
