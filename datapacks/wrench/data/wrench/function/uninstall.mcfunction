# Before switching the pack off: click targets go away. Wrenches do nothing without the pack.
kill @e[type=minecraft:interaction, tag=wrench.target]
scoreboard objectives remove wrench.last
scoreboard objectives remove wrench.tmp
data remove storage wrench:tmp keep
data remove storage wrench:tmp data
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Wrench: you can switch the pack off now."
tellraw @s "Drehschlüssel: Du kannst das Pack jetzt ausschalten."
