# Before switching the pack off. The barrels stay as they are; place them again to use them later.
schedule clear trough:check
kill @e[type=minecraft:marker, tag=trough.trough]
scoreboard objectives remove trough.next
scoreboard objectives remove trough.tmp
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Feeding trough: stopped. You can switch the pack off now. Later, place the troughs again."
tellraw @s "Futtertrog: angehalten. Du kannst das Pack jetzt ausschalten. Später die Tröge neu aufstellen."
