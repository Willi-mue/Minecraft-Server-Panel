execute if score #try hc.tmp matches ..0 run return 0
scoreboard players remove #try hc.tmp 1
function handicap:random
execute store result score #ok hc.tmp run function handicap:pick
execute if score #ok hc.tmp matches 0 run function handicap:try
