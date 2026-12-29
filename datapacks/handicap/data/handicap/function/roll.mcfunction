# A new handicap for everybody; 1 in 10 rolls is lucky and takes all away until the next one (for all at once while #sync is 1)
function handicap:rewind
execute store result score #luck hc.tmp run random value 1..10
execute if score #sync hc.set matches 1 if score #luck hc.tmp matches 1 as @a[gamemode=!spectator] run function handicap:lucky
execute if score #sync hc.set matches 1 if score #luck hc.tmp matches 1 run return 1
execute if score #sync hc.set matches 1 run return run function handicap:roll_same
execute as @a[gamemode=!spectator] run function handicap:roll_one
