scoreboard players set #kind events.state 4
bossbar add events:night {"text": "Goldene Ernte · Golden harvest", "color": "yellow"}
bossbar set events:night max 10000
bossbar set events:night players @a
execute store result storage events:old tick int 1 run gamerule random_tick_speed
gamerule random_tick_speed 6
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Goldene Ernte", "color": "gold", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "Pflanzen wachsen heute Nacht schneller.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Golden harvest", "color": "gold", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "Plants grow faster tonight.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "✿ ", color: "gold"}, {text: "Eine goldene Ernte steht bevor: Pflanzen wachsen schneller.", color: "gold"}]
tellraw @a[scores={lang.de=0}] [{text: "✿ ", color: "gold"}, {text: "A golden harvest: plants grow faster.", color: "gold"}]
function server:events/begin {id: "golden_harvest"}
