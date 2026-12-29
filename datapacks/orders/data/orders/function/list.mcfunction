# Best helper in `rest`, then the same without them
function orders:best
execute if score #best orders.state matches ..0 run return 0
scoreboard players add #place orders.state 1
function orders:list_line with storage orders:data best
execute if score #place orders.state matches ..9 run function orders:list
