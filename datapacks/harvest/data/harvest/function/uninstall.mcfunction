# Run before switching the pack off: stops arming hoes and makes the ones in the players' hands
# normal again (a hoe elsewhere only keeps the extra component if it was armed when put away).
data modify storage harvest:state off set value 1b
execute as @a if items entity @s weapon.mainhand #minecraft:hoes run item modify entity @s weapon.mainhand harvest:disarm
execute as @a if items entity @s weapon.offhand #minecraft:hoes run item modify entity @s weapon.offhand harvest:disarm
# lang.de only exists with a pack that has chat messages; without it: German
execute if score @s lang.de matches 0 run return run tellraw @s "Harvest: hoes reset. You can switch the pack off now."
tellraw @s "Erntehelfer: Hacken zurückgesetzt. Du kannst das Pack jetzt ausschalten."
