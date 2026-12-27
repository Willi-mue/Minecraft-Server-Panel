# As and at a participant after the end; tried every tick, also for those who come back later
execute if data entity @s {Health: 0.0f} run return 0
function relay:hold
execute unless entity @n[type=minecraft:item_display, tag=relay.hold, distance=..4] run return 0
data remove storage relay:tmp b
data modify storage relay:tmp k set value {}
data modify storage relay:tmp k.owner set from entity @s UUID
function relay:own_get with storage relay:tmp k
execute if entity @s[tag=relay.run] run function relay:own_late
execute if entity @s[tag=!relay.run] if data storage relay:tmp b run function relay:own_load
function relay:own_remove with storage relay:tmp k
kill @e[type=minecraft:item_display, tag=relay.hold]
# Watchers, and a runner caught in the middle of a handover
execute if entity @s[gamemode=spectator] run function relay:land
execute if data storage relay:tmp b.respawn run function relay:respawn with storage relay:tmp b.respawn
attribute @s minecraft:max_health modifier remove relay:health
execute if entity @s[tag=relay.food] run effect clear @s minecraft:hunger
tag @s remove relay.food
tag @s remove relay.new
tag @s remove relay.run
tag @s remove relay.w
tag @s remove relay.in
