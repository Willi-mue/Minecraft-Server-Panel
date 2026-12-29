scoreboard players set #kind events.state 2
scoreboard players set #mob events.state 3
scoreboard players set #cap events.state 12
scoreboard players set #dark events.state 1
scoreboard players set #snd events.state 1
bossbar add events:night {"text": "Nebelnacht · Fog night", "color": "white"}
bossbar set events:night max 10000
bossbar set events:night players @a
execute store result storage events:old sleep int 1 run gamerule players_sleeping_percentage
gamerule players_sleeping_percentage 101
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Nebelnacht", "color": "gray", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "Es wird finster, Schritte in der Höhle. Schlafen überspringt die Nacht nicht.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Fog night", "color": "gray", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "It gets dark, footsteps in the caves. Sleeping will not skip the night.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "☾ ", color: "gray"}, {text: "Eine Nebelnacht zieht auf. Bleib wachsam.", color: "gray"}]
tellraw @a[scores={lang.de=0}] [{text: "☾ ", color: "gray"}, {text: "A fog night rolls in. Stay alert.", color: "gray"}]
function server:events/begin {id: "fog"}
