# Everything in one function: nobody can act between taking the items away and handing them on.
# Tried again every tick until somebody can take over and the carrier entity is there
function relay:pick
execute unless entity @a[tag=relay.next] run return 0
execute as @a[tag=relay.next] at @s run function relay:hold
execute as @a[tag=relay.next] at @s unless entity @n[type=minecraft:item_display, tag=relay.hold, distance=..4] run return 0
execute as @a[tag=relay.run] at @s run function relay:hand_in
scoreboard players set #hand relay.tmp 0
scoreboard players set #gone relay.tmp 0
scoreboard players add #turn relay.tmp 1
execute as @a[tag=relay.next] at @s run function relay:take
tag @a remove relay.next
tag @e[tag=relay.vehicle] remove relay.vehicle
function relay:rewind
