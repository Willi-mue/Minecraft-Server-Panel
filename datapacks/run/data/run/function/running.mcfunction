# Every tick while the timer runs and somebody is online
scoreboard players add #ticks run.state 1
execute as @a[scores={run.died=1..}] run function run:died
# A death may have ended the run
execute unless score #phase run.state matches 1 run return 0
# DragonPhase 9 = dying: works no matter who or what killed it
execute as @e[type=minecraft:ender_dragon] if data entity @s {DragonPhase: 9} run return run function run:win
# Killed while it sits on the portal it skips that phase: 0 health at once, and @e only finds the living
execute as @e[type=minecraft:ender_dragon, limit=1] run data modify storage run:data dragon set from entity @s UUID
execute if data storage run:data dragon unless entity @e[type=minecraft:ender_dragon] in minecraft:the_end positioned 0 80 0 summon minecraft:area_effect_cloud run function run:dragon_gone
execute unless score #phase run.state matches 1 run return 0
scoreboard players operation #r run.tmp = #ticks run.state
scoreboard players operation #r run.tmp %= #20 run.tmp
execute unless score #r run.tmp matches 0 run return 0
function run:hud/draw
