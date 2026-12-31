# As and at a player: a random effect until the next one
execute store result score #c wheel.tmp run random value 1..10
execute if score #c wheel.tmp matches 1 run effect give @s minecraft:speed 10 2
execute if score #c wheel.tmp matches 2 run effect give @s minecraft:jump_boost 10 3
execute if score #c wheel.tmp matches 3 run effect give @s minecraft:slowness 10 2
execute if score #c wheel.tmp matches 4 run effect give @s minecraft:levitation 2 1
execute if score #c wheel.tmp matches 5 run effect give @s minecraft:invisibility 10 0
execute if score #c wheel.tmp matches 6 run effect give @s minecraft:nausea 10 0
execute if score #c wheel.tmp matches 7 run effect give @s minecraft:strength 10 1
execute if score #c wheel.tmp matches 8 run effect give @s minecraft:regeneration 10 1
execute if score #c wheel.tmp matches 9 run effect give @s minecraft:blindness 5 0
execute if score #c wheel.tmp matches 10 run effect give @s minecraft:glowing 10 0
# A levitation ends in the air
execute if score #c wheel.tmp matches 4 run effect give @s minecraft:slow_falling 8 0 true
playsound minecraft:entity.witch.drink master @s ~ ~ ~ 1 1
particle minecraft:witch ~ ~1 ~ 0.4 0.6 0.4 0.1 25
