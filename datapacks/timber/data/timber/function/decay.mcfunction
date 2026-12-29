# Runs only while a felled tree still loses leaves
execute as @e[type=minecraft:marker, tag=timber.stump] at @s run function timber:layer
execute if entity @e[type=minecraft:marker, tag=timber.stump] run schedule function timber:decay 1t
