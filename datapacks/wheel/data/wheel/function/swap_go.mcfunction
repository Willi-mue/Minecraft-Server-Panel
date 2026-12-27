scoreboard players operation #to wheel.tmp = @s wheel.tmp
scoreboard players add #to wheel.tmp 1
execute if score #to wheel.tmp > #n wheel.tmp run scoreboard players set #to wheel.tmp 1
scoreboard players reset @s wheel.tmp
execute as @e[type=minecraft:marker, tag=wheel.place] if score @s wheel.tmp = #to wheel.tmp run tag @s add wheel.to
execute at @e[type=minecraft:marker, tag=wheel.to] run tp @s ~ ~ ~ ~ ~
tag @e[type=minecraft:marker, tag=wheel.to] remove wheel.to
# The other one may have been falling, flying or swimming in lava
effect give @s minecraft:slow_falling 10 0 true
effect give @s minecraft:fire_resistance 15 0 true
effect give @s minecraft:resistance 5 2 true
execute at @s run playsound minecraft:entity.enderman.teleport master @s ~ ~ ~ 1 1
