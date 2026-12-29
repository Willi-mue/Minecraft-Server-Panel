# Operators: end the running event now (no message to the players)
function events:stop
tellraw @s {text: "Events: stopped. / Ereignisse: beendet.", color: "gray"}
