# Before switching the pack off. The cauldrons and their water stay.
schedule clear rainbarrel:water
schedule clear rainbarrel:rain
kill @e[type=minecraft:marker, tag=rainbarrel.cauldron]
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Rain barrel: stopped. You can switch the pack off now."
tellraw @s "Regentonne: angehalten. Du kannst das Pack jetzt ausschalten."
