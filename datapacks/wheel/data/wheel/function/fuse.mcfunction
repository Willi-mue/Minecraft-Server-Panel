# Every tick as and at the marker riding a creeper. The creeper explodes with radius 0 (no block damage);
# if it is gone and was not dead (last health in wheel.tmp), it exploded: hurt the players around
scoreboard players set #hp wheel.tmp -1
execute on vehicle store result score #hp wheel.tmp run data get entity @s Health
execute if score #hp wheel.tmp matches 0.. run return run scoreboard players operation @s wheel.tmp = #hp wheel.tmp
execute if score @s wheel.tmp matches 1.. as @e[type=minecraft:player, distance=..2.5] run damage @s 12 minecraft:explosion
execute if score @s wheel.tmp matches 1.. as @e[type=minecraft:player, distance=2.5..4.5] run damage @s 6 minecraft:explosion
execute if score @s wheel.tmp matches 1.. run particle minecraft:explosion_emitter ~ ~ ~
kill @s
