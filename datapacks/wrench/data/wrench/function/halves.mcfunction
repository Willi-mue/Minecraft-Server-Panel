execute store result score #x wrench.tmp run data get entity @s Pos[0] 64
scoreboard players operation #x wrench.tmp %= #64 wrench.tmp
scoreboard players operation #x wrench.tmp /= #32 wrench.tmp
execute store result score #y wrench.tmp run data get entity @s Pos[1] 64
scoreboard players operation #y wrench.tmp %= #64 wrench.tmp
scoreboard players operation #y wrench.tmp /= #32 wrench.tmp
execute store result score #z wrench.tmp run data get entity @s Pos[2] 64
scoreboard players operation #z wrench.tmp %= #64 wrench.tmp
scoreboard players operation #z wrench.tmp /= #32 wrench.tmp
kill @s
