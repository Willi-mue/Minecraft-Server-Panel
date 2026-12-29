execute store result score #dir cursed.state run random value 1..4
execute if score #dir cursed.state matches 1 positioned ~1 ~ ~ run function cursed:spot/move
execute if score #dir cursed.state matches 2 positioned ~-1 ~ ~ run function cursed:spot/move
execute if score #dir cursed.state matches 3 positioned ~ ~ ~1 run function cursed:spot/move
execute if score #dir cursed.state matches 4 positioned ~ ~ ~-1 run function cursed:spot/move
scoreboard players remove #steps cursed.state 1
execute if score #steps cursed.state matches 1.. at @s run function cursed:spot/step
