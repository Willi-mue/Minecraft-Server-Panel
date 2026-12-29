# As the player who just placed a trough. The game does not tell where, so look at every block in reach.
advancement revoke @s only trough:placed
execute at @s positioned ~-6 ~ ~ run function trough:find_y
execute at @s positioned ~-5 ~ ~ run function trough:find_y
execute at @s positioned ~-4 ~ ~ run function trough:find_y
execute at @s positioned ~-3 ~ ~ run function trough:find_y
execute at @s positioned ~-2 ~ ~ run function trough:find_y
execute at @s positioned ~-1 ~ ~ run function trough:find_y
execute at @s positioned ~ ~ ~ run function trough:find_y
execute at @s positioned ~1 ~ ~ run function trough:find_y
execute at @s positioned ~2 ~ ~ run function trough:find_y
execute at @s positioned ~3 ~ ~ run function trough:find_y
execute at @s positioned ~4 ~ ~ run function trough:find_y
execute at @s positioned ~5 ~ ~ run function trough:find_y
execute at @s positioned ~6 ~ ~ run function trough:find_y
execute at @s run playsound minecraft:block.composter.fill_success block @a ~ ~ ~ 1 0.8
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run title @s actionbar "Feeding trough ready: fill it with food"
title @s actionbar "Futtertrog steht: jetzt Futter hineinlegen"
