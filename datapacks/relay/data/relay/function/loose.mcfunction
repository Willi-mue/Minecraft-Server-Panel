function relay:hold
$item replace entity @n[type=minecraft:item_display, tag=relay.hold] contents from entity @s $(slot)
$data modify storage relay:bag $(to).x append from entity @n[type=minecraft:item_display, tag=relay.hold] item
kill @e[type=minecraft:item_display, tag=relay.hold]
