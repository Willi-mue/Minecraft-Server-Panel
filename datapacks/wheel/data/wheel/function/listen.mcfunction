# "Do not move", the real one: once per second as and at every player. Whoever moved since the last second is hit by
# the warden's sonic boom, at most every 4 seconds; the first 4 seconds are free
execute store result score #x wheel.tmp run data get entity @s Pos[0] 10
execute store result score #z wheel.tmp run data get entity @s Pos[2] 10
# (dx * dx + dz * dz) in 1/10 blocks; without a last place (just joined) nothing
scoreboard players set #c wheel.tmp 0
execute if score @s wheel.x matches -2147483648.. run function wheel:listen_moved
scoreboard players operation @s wheel.x = #x wheel.tmp
scoreboard players operation @s wheel.z = #z wheel.tmp
scoreboard players remove @s wheel.hit 1
# More than 15 blocks: died or teleported
execute if score #rest wheel.tmp matches ..15 if score #c wheel.tmp matches 10..22500 unless score @s wheel.hit matches 1.. run function wheel:listen_hit
