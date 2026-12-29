# Run before switching the pack off
schedule clear scarecrow:look
execute as @e[type=minecraft:marker, tag=scarecrow.soil] at @s run function scarecrow:restore with entity @s data
tag @e[type=minecraft:armor_stand] remove scarecrow.on
scoreboard objectives remove scarecrow.soft
scoreboard objectives remove scarecrow.tmp
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Scarecrow: stopped. You can switch the pack off now."
tellraw @s "Vogelscheuche: angehalten. Du kannst das Pack jetzt ausschalten."
