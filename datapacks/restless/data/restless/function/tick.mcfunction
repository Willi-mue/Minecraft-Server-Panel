scoreboard players add #tick restless.tmp 1
execute if score #tick restless.tmp matches ..19 run return 0
scoreboard players set #tick restless.tmp 0
execute store result score #active restless.tmp run function restless:active
execute if score #active restless.tmp matches 0 run return run scoreboard players set @a restless.s 0
execute as @a[gamemode=!spectator, gamemode=!creative] at @s run function restless:check
