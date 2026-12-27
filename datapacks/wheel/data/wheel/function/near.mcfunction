# As and at a player: storage wheel:tmp s.y = 8 blocks above, the highest place to land on (not the Nether roof)
execute store result score #y wheel.tmp run data get entity @s Pos[1]
execute store result storage wheel:tmp s.y int 1 run scoreboard players add #y wheel.tmp 8
