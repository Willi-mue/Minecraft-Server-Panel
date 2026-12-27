# Everybody moves on to the place of the next one, in random order, also between dimensions
scoreboard players set #n wheel.tmp 0
execute as @e[type=minecraft:player, gamemode=!spectator, sort=random] at @s run function wheel:swap_mark
execute as @e[type=minecraft:player, gamemode=!spectator] run function wheel:swap_go
kill @e[type=minecraft:marker, tag=wheel.place]
