# Before switching the pack off: everybody stands up, click targets go away
execute as @e[type=minecraft:item_display, tag=sit.seat] at @s run function sit:stand_up
kill @e[type=minecraft:interaction, tag=sit.target]
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Seats: removed. You can switch the pack off now."
tellraw @s "Sitzplätze: Sitze entfernt. Du kannst das Pack jetzt ausschalten."
