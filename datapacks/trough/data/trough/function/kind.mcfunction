# At a trough, for one kind of animal: feed at most one pair, and only when there is food for both
$execute store result score #food trough.tmp if items block ~ ~ ~ container.* #$(food)
execute if score #food trough.tmp matches ..1 run return 0
# At most 16 of a kind within 24 blocks: farther than they eat, so that a big pen or a second trough counts too. Two in love count as one more: their young is on the way.
$execute store result score #all trough.tmp if entity @e[type=$(type), distance=..24]
$execute store result score #love trough.tmp if entity @e[type=$(type), distance=..24, nbt=!{InLove: 0}]
scoreboard players operation #love trough.tmp += #all trough.tmp
scoreboard players operation #love trough.tmp += #all trough.tmp
execute if score #love trough.tmp matches 31.. run return 0
$execute as @e[type=$(type), distance=..8, nbt={Age: 0, InLove: 0}] run function trough:ready
scoreboard players set #fed trough.tmp 0
execute as @e[tag=trough.ready, distance=..8, sort=nearest] at @s run function trough:pair
tag @e[tag=trough.ready] remove trough.ready
$execute if score #fed trough.tmp matches 1 run function trough:take {food: "$(food)"}
$execute if score #fed trough.tmp matches 1 run function trough:take {food: "$(food)"}
