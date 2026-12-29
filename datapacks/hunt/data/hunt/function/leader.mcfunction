# New leader. The name is needed as plain text (the winner may be offline at the end): a player head has it
scoreboard players reset * hunt.lead
scoreboard players set @s hunt.lead 1
summon minecraft:item_display ~ ~ ~ {Tags: ["hunt.name"], item: {id: "minecraft:player_head", count: 1}}
item modify entity @n[type=minecraft:item_display, tag=hunt.name] contents hunt:head
data modify storage hunt:data leader set from entity @n[type=minecraft:item_display, tag=hunt.name] item.components."minecraft:profile".name
kill @e[type=minecraft:item_display, tag=hunt.name]
