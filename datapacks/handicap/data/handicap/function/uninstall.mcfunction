# Run this while everybody is online: attributes of offline players cannot be reached
function handicap:reset
function handicap:remove_objectives
scoreboard objectives remove hc.sprint
scoreboard objectives remove hc.cave
scoreboard objectives remove hc.still
scoreboard objectives remove hc.x
scoreboard objectives remove hc.z
scoreboard objectives remove hc.jumps
scoreboard objectives remove handicap
scoreboard objectives remove hc.set
scoreboard objectives remove hc.tmp
data remove storage handicap:tmp s
data remove storage handicap:tmp own
function run:hud/remove {id: "handicap"}
tellraw @s[scores={lang.de=0}] "Handicap: everything removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Handicap: alles entfernt. Du kannst das Pack jetzt ausschalten."
