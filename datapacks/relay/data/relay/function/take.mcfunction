# As and at the next runner, still at their old place: the chunk there is certainly loaded
# A watcher has no items. If there are any after all, they join the relay's
function relay:snap_items {to: "rest"}
data modify storage relay:bag body.x append from storage relay:bag rest.inv[]
data modify storage relay:bag body.x append from storage relay:bag rest.x[]
clear @s
data modify storage relay:tmp b set from storage relay:bag body
function relay:fill
data modify storage relay:tmp q set from storage relay:bag body.x
data modify storage relay:tmp who set value {run: 1b}
function relay:queue
tag @s remove relay.w
tag @s add relay.run
scoreboard players operation @s relay.turn = #turn relay.tmp
scoreboard players operation #cur relay.tmp = @s relay.id
function relay:own_mode
# From a dead runner: the last solid ground
execute if data storage relay:bag body{Health: 0.0f} run function relay:move with storage relay:bag safe
execute unless data storage relay:bag body{Health: 0.0f} run function relay:move with storage relay:bag body.at
ride @s mount @e[tag=relay.vehicle, limit=1]
execute store result storage relay:tmp v.level int 1 run scoreboard players get #level relay.tmp
execute store result storage relay:tmp v.points int 1 run scoreboard players get #points relay.tmp
function relay:levels with storage relay:tmp v
effect clear @s
data modify storage relay:tmp fx set from storage relay:bag body.fx
function relay:effects
function relay:grace
function relay:health
# Dead runner: full food like after a respawn
execute store result score #food relay.tmp run data get storage relay:bag body.food
execute if data storage relay:bag body{Health: 0.0f} run scoreboard players set #food relay.tmp 20
scoreboard players set #tries relay.tmp 200
tag @s add relay.food
function relay:respawn with storage relay:bag body.respawn
execute at @s run tp @a[tag=relay.w, tag=!relay.new] ^ ^2 ^-4
# Row in the list of the pack "run"
function run:hud/label {id: "relay", pos: 4, en: [{text: "⚑ ", color: "gold"}, {selector: "@s", color: "yellow"}], de: [{text: "⚑ ", color: "gold"}, {selector: "@s", color: "yellow"}]}
tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"selector": "@s", "color": "gold"}, {"text": " is running now!", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"selector": "@s", "color": "gold"}, {"text": " läuft jetzt!", "color": "yellow"}]
execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.4
function server:relay/took
