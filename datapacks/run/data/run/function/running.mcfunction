# Every tick while the timer runs and somebody is online
scoreboard players add #ticks run.state 1
execute as @a[scores={run.died=1..}] run function run:died
# A death may have ended the run
execute unless score #phase run.state matches 1 run return 0
# DragonPhase 9 = dying: works no matter who or what killed it
execute as @e[type=minecraft:ender_dragon] if data entity @s {DragonPhase: 9} run return run function run:win
scoreboard players operation #r run.tmp = #ticks run.state
scoreboard players operation #r run.tmp %= #20 run.tmp
execute unless score #r run.tmp matches 0 run return 0
function run:format
title @a actionbar {nbt: "time", storage: "run:data", color: "gold", bold: true}
