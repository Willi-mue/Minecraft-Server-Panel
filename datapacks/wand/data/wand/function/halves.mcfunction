execute store result score #x wand.tmp run data get entity @s Pos[0] 64
scoreboard players operation #x wand.tmp %= #64 wand.tmp
scoreboard players operation #x wand.tmp /= #32 wand.tmp
execute store result score #y wand.tmp run data get entity @s Pos[1] 64
scoreboard players operation #y wand.tmp %= #64 wand.tmp
scoreboard players operation #y wand.tmp /= #32 wand.tmp
execute store result score #z wand.tmp run data get entity @s Pos[2] 64
scoreboard players operation #z wand.tmp %= #64 wand.tmp
scoreboard players operation #z wand.tmp /= #32 wand.tmp
kill @s
