# As a player who placed a cauldron, or filled or emptied one. The game does not tell where, so every
# cauldron in reach gets its marker.
advancement revoke @s only rainbarrel:cauldron
execute at @s positioned ~-5 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~-4 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~-3 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~-2 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~-1 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~ ~ ~ run function rainbarrel:find_y
execute at @s positioned ~1 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~2 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~3 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~4 ~ ~ run function rainbarrel:find_y
execute at @s positioned ~5 ~ ~ run function rainbarrel:find_y
