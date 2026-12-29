scoreboard players set #kind events.state 3
bossbar add events:night {"text": "Doppelte XP · Double XP", "color": "green"}
bossbar set events:night max 10000
bossbar set events:night players @a
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Doppelte XP", "color": "green", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "Jeder Abschuss bringt extra Erfahrung.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Double XP", "color": "green", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "Every kill gives extra experience.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "✦ ", color: "green"}, {text: "Heute Nacht gibt es doppelte Erfahrung.", color: "green"}]
tellraw @a[scores={lang.de=0}] [{text: "✦ ", color: "green"}, {text: "Double experience tonight.", color: "green"}]
function server:events/begin {id: "double_xp"}
