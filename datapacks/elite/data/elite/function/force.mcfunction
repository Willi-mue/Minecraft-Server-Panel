# Operators, for trying it out: the nearest monster within 32 blocks becomes an elite
execute as @n[type=#elite:all,tag=!elite.mob,distance=..32] at @s run function elite:make
