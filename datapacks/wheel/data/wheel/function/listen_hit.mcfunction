scoreboard players set @s wheel.hit 4
playsound minecraft:entity.warden.sonic_boom master @a ~ ~ ~ 2 1
playsound minecraft:entity.warden.roar master @s ^ ^ ^-4 1 1
particle minecraft:sonic_boom ^ ^1 ^1.5
particle minecraft:sonic_boom ^ ^1 ^3
particle minecraft:sculk_soul ~ ~1 ~ 0.4 0.6 0.4 0.05 20
title @s times 0 30 10
title @s[scores={lang.de=0}] subtitle {text: "Do not move!", color: "gray"}
title @s[scores={lang.de=1}] subtitle {text: "Nicht bewegen!", color: "gray"}
title @s[scores={lang.de=0}] title {text: "It heard you", color: "dark_aqua", bold: true}
title @s[scores={lang.de=1}] title {text: "Es hat dich gehört", color: "dark_aqua", bold: true}
damage @s 10 minecraft:sonic_boom
