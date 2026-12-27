$execute unless data storage relay:tmp b.$(from) run return 0
$data modify entity @n[type=minecraft:item_display, tag=relay.hold] item set from storage relay:tmp b.$(from)
$item replace entity @s $(slot) from entity @n[type=minecraft:item_display, tag=relay.hold] contents
