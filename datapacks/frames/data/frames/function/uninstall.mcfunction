# Invisible frames stay invisible without the pack (that is plain vanilla data). Run this before
# switching the pack off to make all loaded ones visible again; their panes drop.
execute as @e[type=#frames:frames, nbt={Invisible: 1b}] run data merge entity @s {Invisible: 0b}
execute as @e[type=minecraft:marker, tag=frames.pane] at @s run function frames:drop_pane
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Frames: loaded frames are visible again. You can switch the pack off now."
tellraw @s "Rahmen: geladene Rahmen wieder sichtbar. Du kannst das Pack jetzt ausschalten."
