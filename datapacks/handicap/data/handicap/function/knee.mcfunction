# As and at a player
execute unless score @s hc.jumps matches 10.. run return 0
scoreboard players set @s hc.jumps 0
damage @s 2 minecraft:generic
playsound minecraft:entity.skeleton.hurt master @s ~ ~ ~ 1 0.7
