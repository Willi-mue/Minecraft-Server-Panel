# As the walking marker, at the start: wander a few blocks through free space, so the place is never in a wall and
# always connected to the player. After 12 bad tries the start itself is taken (the player fitted there).
tp @s ~ ~ ~
execute store result score #steps cursed.state run random value 4..9
execute at @s run function cursed:spot/step
execute store success score #good cursed.state at @s unless entity @e[type=minecraft:marker,tag=cursed.start,distance=..1.9]
# Not above lava, water, fire, fences; swimming in water is fine
execute at @s if block ~ ~ ~ #cursed:free if block ~ ~-1 ~ #cursed:bad_floor run scoreboard players set #good cursed.state 0
execute if score #good cursed.state matches 1 run return 1
scoreboard players remove #try cursed.state 1
execute if score #try cursed.state matches 1.. run return run function cursed:spot/find
tp @s ~ ~ ~
