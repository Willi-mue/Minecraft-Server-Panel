# The turn is over. The runner goes up first: that closes an open container and its loose items return to
# the inventory. relay:finish passes everything on a few ticks later
execute if score #hand relay.tmp matches 1.. run return 0
function relay:pick
execute unless entity @a[tag=relay.next] run return 0
execute if entity @a[tag=relay.next, tag=relay.run] run return run function relay:rewind
# On the death screen: wait up to 15 seconds for the respawn
execute if data storage relay:bag body{Health: 0.0f} run scoreboard players add #dead relay.tmp 1
execute if data storage relay:bag body{Health: 0.0f} if score #dead relay.tmp matches ..15 run return 0
scoreboard players set #dead relay.tmp 0
tag @e[tag=relay.vehicle] remove relay.vehicle
execute as @a[tag=relay.run] on vehicle run tag @s add relay.vehicle
scoreboard players set #hand relay.tmp 5
effect clear @a[tag=relay.next]
effect give @a[tag=relay.next] minecraft:instant_health 1 10 true
execute as @a[tag=relay.run] at @s unless function relay:dead run function relay:leave_body
