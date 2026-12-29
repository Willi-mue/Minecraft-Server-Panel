# As a marker at the player's eyes: e = eyes, d = 16 blocks along the line of sight, in 1/64 block
execute store result score #ex hammer.tmp run data get entity @s Pos[0] 64
execute store result score #ey hammer.tmp run data get entity @s Pos[1] 64
execute store result score #ez hammer.tmp run data get entity @s Pos[2] 64
tp @s ^ ^ ^16
execute store result score #dx hammer.tmp run data get entity @s Pos[0] 64
execute store result score #dy hammer.tmp run data get entity @s Pos[1] 64
execute store result score #dz hammer.tmp run data get entity @s Pos[2] 64
kill @s
scoreboard players operation #dx hammer.tmp -= #ex hammer.tmp
execute if score #dx hammer.tmp matches 0 run scoreboard players set #dx hammer.tmp 1
scoreboard players operation #dy hammer.tmp -= #ey hammer.tmp
execute if score #dy hammer.tmp matches 0 run scoreboard players set #dy hammer.tmp 1
scoreboard players operation #dz hammer.tmp -= #ez hammer.tmp
execute if score #dz hammer.tmp matches 0 run scoreboard players set #dz hammer.tmp 1
