# An extra blood moon mob: gear, speed, double loot (then the plain part of dressing)
attribute @s minecraft:movement_speed modifier add events:haste 0.15 add_multiplied_base
execute if entity @s[type=minecraft:zombie] run item replace entity @s armor.head with minecraft:iron_helmet
execute if entity @s[type=minecraft:skeleton] run item replace entity @s armor.head with minecraft:iron_helmet
execute if entity @s[type=minecraft:zombie] run data merge entity @s {DeathLootTable: "events:bm/zombie"}
execute if entity @s[type=minecraft:skeleton] run data merge entity @s {DeathLootTable: "events:bm/skeleton"}
execute if entity @s[type=minecraft:spider] run data merge entity @s {DeathLootTable: "events:bm/spider"}
function events:mobs/dress
