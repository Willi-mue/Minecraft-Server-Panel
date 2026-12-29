# Block gone, however it went: its displays go too. What it drops is the job of the loot table.
schedule function nursery:clean 10t
execute at @e[type=minecraft:block_display, tag=nursery.block] if loaded ~ ~-1 ~ unless block ~ ~-1 ~ minecraft:jukebox{components: {"minecraft:custom_data": {nursery: 1b}}} run kill @e[type=minecraft:block_display, tag=nursery.part, distance=..0.1]
