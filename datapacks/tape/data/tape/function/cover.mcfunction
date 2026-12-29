execute unless block ~ ~ ~ #tape:usable run return 0
execute align xyz positioned ~0.5 ~-0.01 ~0.5 if entity @e[type=minecraft:interaction, tag=tape.cover, distance=..0.1] run return run tag @e[type=minecraft:interaction, tag=tape.cover, distance=..0.1] remove tape.old
execute align xyz positioned ~0.5 ~-0.01 ~0.5 run summon minecraft:interaction ~ ~ ~ {Tags: ["tape.cover"], width: 1.02f, height: 1.02f, response: true}
