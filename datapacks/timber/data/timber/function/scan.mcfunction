# At a log: mark it, count it, look at what touches it, go on to the next ones
execute if score #logs timber.tmp matches 257.. run return 0
# At most 8 blocks sideways from the broken log, so touching trees do not all fall
execute positioned ~-8.5 ~-64 ~-8.5 unless entity @e[type=minecraft:marker, tag=timber.new, dx=16, dy=128, dz=16] run return 0
summon minecraft:marker ~ ~ ~ {Tags: ["timber.log"]}
scoreboard players add #logs timber.tmp 1
execute if block ~ ~-1 ~ #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~ ~1 ~ #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~ ~ ~-1 #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~ ~ ~1 #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~-1 ~ ~ #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~1 ~ ~ #minecraft:leaves[persistent=false] run scoreboard players add #leaves timber.tmp 1
execute if block ~ ~-1 ~ #timber:built run scoreboard players set #built timber.tmp 1
execute if block ~ ~1 ~ #timber:built run scoreboard players set #built timber.tmp 1
execute if block ~ ~ ~-1 #timber:built run scoreboard players set #built timber.tmp 1
execute if block ~ ~ ~1 #timber:built run scoreboard players set #built timber.tmp 1
execute if block ~-1 ~ ~ #timber:built run scoreboard players set #built timber.tmp 1
execute if block ~1 ~ ~ #timber:built run scoreboard players set #built timber.tmp 1
$function timber:around {id: "$(id)"}
