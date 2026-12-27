execute at @a[limit=1] run summon minecraft:item_display ~ ~ ~ {UUID: uuid("6f6e6562-6167-4000-8000-000000000001")}
scoreboard players set #fresh onebag.t 0
execute if data storage onebag:t D[0] run function onebag:settle
execute if score #fresh onebag.t matches 1 run tag @e[type=minecraft:item, tag=onebag.fresh] remove onebag.fresh
execute if data storage onebag:t G[0] run function onebag:drop
function onebag:push
kill 6f6e6562-6167-4000-8000-000000000001
data modify storage onebag:bag s set from storage onebag:t c
function onebag:build
data modify storage onebag:t probe set from storage onebag:bag raw
