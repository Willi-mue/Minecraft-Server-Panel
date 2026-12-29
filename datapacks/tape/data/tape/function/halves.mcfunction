execute store result score #x tape.tmp run data get entity @s Pos[0] 64
scoreboard players operation #x tape.tmp %= #64 tape.tmp
scoreboard players operation #x tape.tmp /= #32 tape.tmp
execute store result score #y tape.tmp run data get entity @s Pos[1] 64
scoreboard players operation #y tape.tmp %= #64 tape.tmp
scoreboard players operation #h tape.tmp = #y tape.tmp
scoreboard players operation #y tape.tmp /= #32 tape.tmp
execute store result score #z tape.tmp run data get entity @s Pos[2] 64
scoreboard players operation #z tape.tmp %= #64 tape.tmp
scoreboard players operation #z tape.tmp /= #32 tape.tmp
kill @s
