$item replace entity @s $(slot) from entity @n[type=minecraft:item_display, tag=relay.hold] contents
kill @e[type=minecraft:item_display, tag=relay.hold]
return 1
