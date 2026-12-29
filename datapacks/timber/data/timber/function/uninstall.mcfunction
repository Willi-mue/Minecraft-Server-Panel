# Run before switching the pack off
schedule clear timber:decay
kill @e[type=minecraft:marker, tag=timber.stump]
scoreboard objectives remove timber.wooden
scoreboard objectives remove timber.stone
scoreboard objectives remove timber.copper
scoreboard objectives remove timber.iron
scoreboard objectives remove timber.golden
scoreboard objectives remove timber.diamond
scoreboard objectives remove timber.netherite
scoreboard objectives remove timber.tmp
data remove storage timber:run id
execute if score @s lang.de matches 0 run return run tellraw @s "Timber: stopped. You can switch the pack off now."
tellraw @s "Baumfäller: angehalten. Du kannst das Pack jetzt ausschalten."
