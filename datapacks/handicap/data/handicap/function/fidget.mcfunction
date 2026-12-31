# As a player: hc.still = seconds in the same block
execute store result score #x hc.tmp run data get entity @s Pos[0]
execute store result score #z hc.tmp run data get entity @s Pos[2]
scoreboard players add @s hc.still 1
execute unless score @s hc.x = #x hc.tmp run scoreboard players set @s hc.still 0
execute unless score @s hc.z = #z hc.tmp run scoreboard players set @s hc.still 0
scoreboard players operation @s hc.x = #x hc.tmp
scoreboard players operation @s hc.z = #z hc.tmp
execute if score @s hc.still matches 6.. run effect give @s minecraft:hunger 2 9 true
