# Every tick for each star, at its position and in its direction
scoreboard players remove @s events.state 1
execute if entity @s[tag=events.land] if score @s events.state matches ..0 run function events:stars/land
execute if score @s events.state matches ..0 run return run kill @s
particle minecraft:dust{color: [1.0, 0.93, 0.65], scale: 2.5} ~ ~ ~ 0.1 0.1 0.1 0 2 force @a[distance=..160]
particle minecraft:end_rod ~ ~ ~ 0.15 0.15 0.15 0.01 2 force @a[distance=..160]
tp @s ^ ^ ^2
