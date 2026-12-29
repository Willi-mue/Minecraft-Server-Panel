# In half blocks, so that borders with an odd width fit
execute store result score #x wand.tmp run data get entity @s Pos[0] 2
execute store result score #z wand.tmp run data get entity @s Pos[2] 2
kill @s
