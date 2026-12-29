# Turns only when the last use is more than gap ticks ago
execute store result score #now wrench.tmp run time query gametime
scoreboard players operation #since wrench.tmp = #now wrench.tmp
scoreboard players operation #since wrench.tmp -= @s wrench.last
scoreboard players operation @s wrench.last = #now wrench.tmp
$execute if score #since wrench.tmp matches 0..$(gap) run return 0
execute unless entity @s[gamemode=survival] unless entity @s[gamemode=creative] run return 0
function wrench:look {aim: 0}
