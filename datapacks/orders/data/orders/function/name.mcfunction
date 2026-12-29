# Name of @s as plain text in `me` (they may be offline later): a player head has it
summon minecraft:item_display ~ ~ ~ {Tags: ["orders.name"], item: {id: "minecraft:player_head", count: 1}}
item modify entity @n[type=minecraft:item_display, tag=orders.name] contents orders:head
data modify storage orders:data me.name set from entity @n[type=minecraft:item_display, tag=orders.name] item.components."minecraft:profile".name
kill @e[type=minecraft:item_display, tag=orders.name]
