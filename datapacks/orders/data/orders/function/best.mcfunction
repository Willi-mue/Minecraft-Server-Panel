# #best = most items of anybody in `rest`, `best` = that player
scoreboard players set #best orders.state 0
data modify storage orders:data scan set from storage orders:data rest
function orders:scan
