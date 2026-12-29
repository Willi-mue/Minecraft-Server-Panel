# One extra mob near each player (every 2 s in a blood moon, every 3 s in a fog night)
execute if score #kind events.state matches 1 run scoreboard players set #mob events.state 2
execute if score #kind events.state matches 2 run scoreboard players set #mob events.state 3
execute as @a at @s if dimension minecraft:overworld run function events:mobs/spawn_one
execute if score #kind events.state matches 1 as @e[tag=events.new] run function events:blood/dress
execute if score #kind events.state matches 2 as @e[tag=events.new] run function events:mobs/dress
