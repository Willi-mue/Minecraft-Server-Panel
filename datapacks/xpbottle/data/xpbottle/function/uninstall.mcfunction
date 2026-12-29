# Before switching the pack off: click targets go away. Filled bottles keep their amount, but without
# the pack drinking one gives nothing.
kill @e[type=minecraft:interaction, tag=xpbottle.target]
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "XP bottles: you can switch the pack off now. Drink no filled bottle until it is on again: its XP would be lost."
tellraw @s "XP-Flaschen: Du kannst das Pack jetzt ausschalten. Trink volle Flaschen erst, wenn es wieder an ist, sonst sind ihre XP weg."
