# Turns this monster into an elite
# Named or persistent ones may belong to a player or carry a player's items
execute if data entity @s CustomName run return 0
execute if data entity @s {PersistenceRequired: 1b} run return 0
tag @s add elite.seen
tag @s add elite.mob
scoreboard players add #id elite.state 1
scoreboard players operation @s elite.id = #id elite.state
attribute @s minecraft:max_health modifier add elite:health 2 add_multiplied_base
execute store result entity @s Health float 1 run attribute @s minecraft:max_health get
execute if entity @s[type=#elite:armored] run function elite:mob/gear
execute if entity @s[type=minecraft:creeper] run data modify entity @s ExplosionRadius set value 5b
execute unless entity @s[type=#elite:armored] unless entity @s[type=minecraft:creeper] run attribute @s minecraft:attack_damage modifier add elite:damage 0.5 add_multiplied_base
execute unless entity @s[type=#elite:armored] run attribute @s minecraft:movement_speed modifier add elite:speed 0.15 add_multiplied_base
# A random name, or the nightmare of a nearby player whom this kind has killed 5 times or more
execute store result score #n elite.state run data get storage elite:names list
execute store result storage elite:tmp i int 1 run random value 0..9999
execute store result score #i elite.state run data get storage elite:tmp i
scoreboard players operation #i elite.state %= #n elite.state
execute store result storage elite:tmp i int 1 run scoreboard players get #i elite.state
function elite:mob/pick with storage elite:tmp
execute if entity @s[type=minecraft:zombie] run function elite:mob/nemesis {t: "zombie"}
execute if entity @s[type=minecraft:husk] run function elite:mob/nemesis {t: "husk"}
execute if entity @s[type=minecraft:drowned] run function elite:mob/nemesis {t: "drowned"}
execute if entity @s[type=minecraft:skeleton] run function elite:mob/nemesis {t: "skeleton"}
execute if entity @s[type=minecraft:stray] run function elite:mob/nemesis {t: "stray"}
execute if entity @s[type=minecraft:bogged] run function elite:mob/nemesis {t: "bogged"}
execute if entity @s[type=minecraft:parched] run function elite:mob/nemesis {t: "parched"}
execute if entity @s[type=minecraft:creeper] run function elite:mob/nemesis {t: "creeper"}
execute if entity @s[type=minecraft:spider] run function elite:mob/nemesis {t: "spider"}
execute if entity @s[type=minecraft:cave_spider] run function elite:mob/nemesis {t: "cave_spider"}
execute if entity @s[type=minecraft:wither_skeleton] run function elite:mob/nemesis {t: "wither_skeleton"}
execute if entity @s[type=minecraft:blaze] run function elite:mob/nemesis {t: "blaze"}
execute if entity @s[type=minecraft:hoglin] run function elite:mob/nemesis {t: "hoglin"}
execute if entity @s[type=minecraft:piglin_brute] run function elite:mob/nemesis {t: "piglin_brute"}
function elite:mob/name with storage elite:tmp name
function elite:mob/pulse
