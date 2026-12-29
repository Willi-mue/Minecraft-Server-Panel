# Everybody comes to one of the players, also from another dimension
execute at @e[type=minecraft:player, gamemode=!spectator, sort=random, limit=1] run tp @e[type=minecraft:player, gamemode=!spectator] ~ ~ ~
execute as @e[type=minecraft:player, gamemode=!spectator] at @s run particle minecraft:heart ~ ~1 ~ 0.6 0.6 0.6 0 8
