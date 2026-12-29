# Operators: no more random events (a running one is stopped too)
scoreboard players set #on events.state 0
function events:stop
tellraw @s {text: "Events: off (no random events). Back on with /function events:admin/on. / Ereignisse: aus.", color: "gray"}
