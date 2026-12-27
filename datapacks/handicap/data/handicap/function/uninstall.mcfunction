# Run this while everybody is online: attributes of offline players cannot be reached
function handicap:reset
function handicap:remove_objectives
scoreboard objectives remove hc.sprint
scoreboard objectives remove handicap
scoreboard objectives remove hc.set
scoreboard objectives remove hc.tmp
data remove storage handicap:tmp s
bossbar remove handicap:next
tellraw @s "Handicap: everything removed. You can switch the pack off now."
