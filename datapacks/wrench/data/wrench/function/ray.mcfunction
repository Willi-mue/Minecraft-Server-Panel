execute if function wrench:solid align xyz positioned ~0.5 ~0.5 ~0.5 run return run function wrench:hit
scoreboard players remove #steps wrench.tmp 1
execute if score #steps wrench.tmp matches 0.. positioned ^ ^ ^0.05 run return run function wrench:ray
