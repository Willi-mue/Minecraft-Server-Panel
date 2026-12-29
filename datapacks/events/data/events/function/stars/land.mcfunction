# Only light, sound and loot: no explosion, so no damage to blocks or players
loot spawn ~ ~0.3 ~ loot events:star
execute as @e[type=minecraft:item,distance=..2,nbt={Age: 0s}] run data merge entity @s {Glowing: true}
tag @e[type=minecraft:item,distance=..2,nbt={Age: 0s}] add server.star
particle minecraft:end_rod ~ ~0.5 ~ 0.3 0.3 0.3 0.15 60 force @a[distance=..160]
particle minecraft:firework ~ ~0.5 ~ 0.2 0.2 0.2 0.2 40 force @a[distance=..160]
playsound minecraft:block.amethyst_block.chime ambient @a[distance=..48] ~ ~ ~ 3 0.8
playsound minecraft:entity.firework_rocket.twinkle ambient @a[distance=..48] ~ ~ ~ 3 1
title @a[scores={lang.de=1},distance=..48] actionbar {"text": "★ Eine Sternschnuppe ist in der Nähe gelandet!", "color": "light_purple"}
title @a[scores={lang.de=0},distance=..48] actionbar {"text": "★ A shooting star landed close by!", "color": "light_purple"}
