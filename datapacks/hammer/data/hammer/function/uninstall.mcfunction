# Run before switching the pack off
scoreboard objectives remove hammer.iron
scoreboard objectives remove hammer.diamond
scoreboard objectives remove hammer.netherite
scoreboard objectives remove hammer.tmp
data remove storage hammer:run unbreaking
data remove storage hammer:run damage
execute if score @s lang.de matches 0 run return run tellraw @s "Hammer: stopped. You can switch the pack off now. Hammers stay as normal pickaxes."
tellraw @s "Abrisshammer: angehalten. Du kannst das Pack jetzt ausschalten. Die Hämmer bleiben normale Spitzhacken."
