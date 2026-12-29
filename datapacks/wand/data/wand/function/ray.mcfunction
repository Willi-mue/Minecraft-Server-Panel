# Line of sight in 0.02 block steps up to the first block, then again in 0.002 steps
execute if function wand:solid run scoreboard players set #steps wand.tmp 12
execute if score #steps wand.tmp matches 12 positioned ^ ^ ^-0.02 run return run function wand:ray_fine
scoreboard players remove #steps wand.tmp 1
execute if score #steps wand.tmp matches 13.. positioned ^ ^ ^0.02 run return run function wand:ray
