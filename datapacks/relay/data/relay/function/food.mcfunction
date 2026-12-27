# As the runner after a handover: strong hunger down to the value, or saturation up to it
scoreboard players remove #tries relay.tmp 1
execute store result score #t relay.tmp run data get entity @s foodLevel
execute if score #tries relay.tmp matches 1.. if score #t relay.tmp > #food relay.tmp run return run effect give @s minecraft:hunger 1 255 true
execute if score #tries relay.tmp matches ..198 run effect clear @s minecraft:hunger
tag @s remove relay.food
scoreboard players operation #food relay.tmp -= #t relay.tmp
execute if score #food relay.tmp matches ..0 run return 0
execute store result storage relay:tmp v.n int 1 run scoreboard players remove #food relay.tmp 1
function relay:feed with storage relay:tmp v
