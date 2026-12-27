execute store result score #x restless.tmp run data get entity @s Pos[0]
execute store result score #y restless.tmp run data get entity @s Pos[1]
execute store result score #z restless.tmp run data get entity @s Pos[2]
scoreboard players add @s restless.s 1
execute unless score @s restless.x = #x restless.tmp run scoreboard players set @s restless.s 0
execute unless score @s restless.y = #y restless.tmp run scoreboard players set @s restless.s 0
execute unless score @s restless.z = #z restless.tmp run scoreboard players set @s restless.s 0
scoreboard players operation @s restless.x = #x restless.tmp
scoreboard players operation @s restless.y = #y restless.tmp
scoreboard players operation @s restless.z = #z restless.tmp
execute if score @s restless.s matches 7..9 run playsound minecraft:block.note_block.hat master @s ~ ~ ~ 1 1
execute if score @s restless.s matches 7.. run particle minecraft:flame ~ ~0.1 ~ 0.3 0 0.3 0.01 12
execute if score @s restless.s matches 10.. run damage @s 1 minecraft:hot_floor
