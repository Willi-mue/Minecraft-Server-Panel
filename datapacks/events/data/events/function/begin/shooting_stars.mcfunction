scoreboard players set #kind events.state 6
scoreboard players set #fall events.state 15
bossbar add events:night {"text": "Sternschnuppennacht · Shooting stars", "color": "light_purple"}
bossbar set events:night max 10000
bossbar set events:night players @a
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Sternschnuppennacht", "color": "light_purple", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "Schau nach oben! Manche landen ganz in der Nähe.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Shooting stars", "color": "light_purple", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "Look up! Some of them land close by.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "★ ", color: "light_purple"}, {text: "Sternschnuppen ziehen über den Himmel. Wo eine landet, liegt etwas Beute.", color: "light_purple"}]
tellraw @a[scores={lang.de=0}] [{text: "★ ", color: "light_purple"}, {text: "Shooting stars cross the sky. Where one lands, there is some loot.", color: "light_purple"}]
function server:events/begin {id: "shooting_stars"}
