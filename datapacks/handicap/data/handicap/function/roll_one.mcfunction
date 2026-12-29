# As a player: try random handicaps until one is new to them, no repeats before they had (nearly) all
execute unless score #sync hc.set matches 1 store result score #luck hc.tmp run random value 1..10
execute if score #luck hc.tmp matches 1 run return run function handicap:lucky
scoreboard players set #fresh hc.tmp 1
scoreboard players set #try hc.tmp 60
function handicap:try
execute if score #ok hc.tmp matches 1 run return 1
function handicap:forget
scoreboard players set #try hc.tmp 60
function handicap:try
