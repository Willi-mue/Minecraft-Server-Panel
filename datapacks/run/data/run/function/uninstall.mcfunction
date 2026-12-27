function #run:stop
scoreboard objectives remove run
scoreboard objectives remove run.died
scoreboard objectives remove run.deaths
scoreboard objectives remove run.tmp
# The other challenge packs read #phase: not set = always on
scoreboard players reset * run.state
data remove storage run:data t
data remove storage run:data time
data remove storage run:data splits
tellraw @s "Dragon run: timer removed. You can switch the pack off now."
