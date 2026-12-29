schedule function nursery:plant 40t
execute at @e[type=minecraft:block_display, tag=nursery.block] if entity @a[distance=..64] run function nursery:garden
