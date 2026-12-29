scoreboard players set #kind events.state 5
scoreboard players set #left events.state 300
bossbar add events:night {"text": "Glücksstunde · Lucky fishing", "color": "aqua"}
bossbar set events:night max 300
bossbar set events:night players @a
title @a times 10 80 20
title @a[scores={lang.de=1}] title {"text": "Glücksstunde", "color": "aqua", "bold": true}
title @a[scores={lang.de=1}] subtitle {"text": "5 Minuten lang beißen beim Angeln viel mehr Schätze an.", "color": "gray"}
title @a[scores={lang.de=0}] title {"text": "Lucky fishing", "color": "aqua", "bold": true}
title @a[scores={lang.de=0}] subtitle {"text": "For 5 minutes, fishing brings up far more treasure.", "color": "gray"}
tellraw @a[scores={lang.de=1}] [{text: "★ ", color: "aqua"}, {text: "Glücksstunde beim Angeln! 5 Minuten lang mehr Schätze und kein Müll (Schätze nur in offenem Wasser).", color: "aqua"}]
tellraw @a[scores={lang.de=0}] [{text: "★ ", color: "aqua"}, {text: "Lucky fishing hour! More treasure and no junk for 5 minutes (treasure only in open water).", color: "aqua"}]
function server:events/begin {id: "fishing"}
