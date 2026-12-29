# 5-4-3-2-1, then run:go. The first run in a new world: operators only, /function run:start
execute if score #count run.tmp matches 1.. run return 0
execute if score #phase run.state matches 1..2 run return 0
# The world has to move for the countdown (and for the load functions of packs switched on meanwhile);
# the players are held until run:go
execute if score #hold run.state matches 1 run function run:hold/unfreeze
scoreboard players set #count run.tmp 100
scoreboard players set #fw run.tmp 0
