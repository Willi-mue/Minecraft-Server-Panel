execute if function wand:solid run return run function wand:hit
scoreboard players remove #steps wand.tmp 1
execute if score #steps wand.tmp matches 1.. positioned ^ ^ ^0.002 run return run function wand:ray_fine
