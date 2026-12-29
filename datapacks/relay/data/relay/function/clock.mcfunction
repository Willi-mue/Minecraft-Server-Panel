# Once per second
scoreboard players set #tick relay.tmp 0
execute as @a[tag=relay.in] run attribute @s minecraft:max_health modifier remove relay:health
execute at @a[tag=relay.run, limit=1] run tag @a[tag=relay.w, distance=..48] add relay.near
execute if entity @a[tag=relay.run] if score #hand relay.tmp matches 0 as @a[tag=relay.w, tag=!relay.new, tag=!relay.near] run function relay:fetch
tag @a remove relay.near
execute store result score #active relay.tmp run function relay:active
execute if score #active relay.tmp matches 0 run return 0
execute if score #hand relay.tmp matches 1.. run return 0
execute unless entity @a[tag=relay.run] run return run function relay:gone
scoreboard players set #gone relay.tmp 0
scoreboard players remove #left relay.tmp 1
execute if score #left relay.tmp matches 10 run function relay:warn
execute if score #left relay.tmp matches 1..3 as @a at @s run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 1 1
execute if score #left relay.tmp matches ..0 run function relay:handover
execute if score #left relay.tmp matches 0.. run function run:hud/left {id: "relay", of: "#left relay.tmp"}
