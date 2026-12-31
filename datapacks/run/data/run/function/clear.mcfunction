scoreboard players set #ticks run.state 0
scoreboard players reset * run.deaths
scoreboard players reset * run.kills
scoreboard players reset * run.jumps
scoreboard players reset * run.split
scoreboard players set @a run.died 0
scoreboard players set #all run.deaths 0
data remove storage run:data splits
data remove storage run:data dragon
function run:format
