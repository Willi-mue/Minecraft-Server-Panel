# Health cannot be set. The new runner was healed; a lower maximum for a moment cuts it down to the value
execute store result score #h relay.tmp run data get storage relay:bag body.Health 100
execute if score #h relay.tmp matches ..0 run return 0
execute store result score #t relay.tmp run attribute @s minecraft:max_health get 100
scoreboard players operation #h relay.tmp -= #t relay.tmp
execute if score #h relay.tmp matches 0.. run return 0
execute store result storage relay:tmp v.h double 0.01 run scoreboard players get #h relay.tmp
function relay:health_set with storage relay:tmp v
# relay:clock removes it: at least 10 ticks from now
scoreboard players set #tick relay.tmp 10
