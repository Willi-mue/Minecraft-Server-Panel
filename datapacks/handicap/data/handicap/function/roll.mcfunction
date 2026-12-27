# A new handicap for everybody
function handicap:rewind
execute if score #sync hc.set matches 1 run return run function handicap:roll_same
execute as @a[gamemode=!spectator] run function handicap:roll_one
