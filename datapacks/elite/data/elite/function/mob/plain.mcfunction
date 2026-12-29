data remove entity @s DeathLootTable
data remove entity @s CustomName
data remove entity @s CustomNameVisible
data remove entity @s data.elite
execute if entity @s[type=minecraft:creeper] run data modify entity @s ExplosionRadius set value 3b
attribute @s minecraft:max_health modifier remove elite:health
attribute @s minecraft:attack_damage modifier remove elite:damage
attribute @s minecraft:movement_speed modifier remove elite:speed
tag @s remove elite.mob
tag @s remove events.seen
