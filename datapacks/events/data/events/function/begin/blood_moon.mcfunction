scoreboard players set #kind events.state 1
scoreboard players set #mob events.state 2
scoreboard players set #cap events.state 30
scoreboard players set #bm events.state 0
function events:sky/on
bossbar add events:night {"text": "Blutmond · Blood moon", "color": "red"}
bossbar set events:night max 10000
bossbar set events:night players @a
execute store result storage events:old sleep int 1 run gamerule players_sleeping_percentage
gamerule players_sleeping_percentage 101
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Blutmond", "color": "dark_red", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "Doppelt so viele Mobs, doppelte Beute und XP. Schlafen überspringt die Nacht nicht.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Blood moon", "color": "dark_red", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "Twice the mobs, double loot and XP. Sleeping will not skip the night.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "☾ ", color: "dark_red"}, {text: "Ein Blutmond steigt auf! Die Nacht ist gefährlich, die Beute gut.", color: "red"}]
tellraw @a[scores={lang.de=0}] [{text: "☾ ", color: "dark_red"}, {text: "A blood moon rises! The night is dangerous, the loot is good.", color: "red"}]
function server:events/begin {id: "blood_moon"}
function server:events/moon
