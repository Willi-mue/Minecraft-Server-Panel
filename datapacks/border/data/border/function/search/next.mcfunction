# The next stronghold: the nearest one seen from up to four places (the first ring has three)
execute if data storage border:tmp area run function border:search/unload with storage border:tmp area
scoreboard players add #attempt border.tmp 1
execute if score #attempt border.tmp matches 5.. run return run function border:search/found
scoreboard players set #wait border.tmp 0
data modify storage border:tmp origin set value {x: 0, z: 0}
execute if score #attempt border.tmp matches 2 run data modify storage border:tmp origin set value {x: 2000, z: 0}
execute if score #attempt border.tmp matches 3 run data modify storage border:tmp origin set value {x: -1000, z: 1700}
execute if score #attempt border.tmp matches 4 run data modify storage border:tmp origin set value {x: -1000, z: -1700}
data remove storage border:tmp map
execute as @r at @s summon minecraft:item_display run function border:search/locate with storage border:tmp origin
# No strongholds in this world: around the place itself
execute store result score #sx border.tmp run data get storage border:tmp origin.x
execute store result score #sz border.tmp run data get storage border:tmp origin.z
execute if data storage border:tmp map store result score #sx border.tmp run data get storage border:tmp map.x
execute if data storage border:tmp map store result score #sz border.tmp run data get storage border:tmp map.z
# The middle of its chunk: every place to try is one chunk
scoreboard players operation #sx border.tmp /= #16 border.tmp
scoreboard players operation #sx border.tmp *= #16 border.tmp
scoreboard players add #sx border.tmp 8
scoreboard players operation #sz border.tmp /= #16 border.tmp
scoreboard players operation #sz border.tmp *= #16 border.tmp
scoreboard players add #sz border.tmp 8
execute if score #attempt border.tmp matches 1 run scoreboard players operation #x border.tmp = #sx border.tmp
execute if score #attempt border.tmp matches 1 run scoreboard players operation #z border.tmp = #sz border.tmp
function border:search/offsets
