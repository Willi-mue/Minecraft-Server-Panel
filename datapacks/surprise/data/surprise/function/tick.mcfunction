scoreboard players add #tick surprise.tmp 1
execute if score #tick surprise.tmp matches ..19 run return 0
scoreboard players set #tick surprise.tmp 0
execute store result score #active surprise.tmp run function surprise:active
execute if score #active surprise.tmp matches 0 run return 0
execute unless entity @a run return 0
scoreboard players remove #left surprise.tmp 1
execute if score #left surprise.tmp matches 1.. run return 0
function surprise:run_start
execute as @a[gamemode=!spectator] at @s run function surprise:give
