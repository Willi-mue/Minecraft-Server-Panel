# relay:tmp q[] (items) -> due[] with the receiver in relay:tmp who
execute unless data storage relay:tmp q[0] run return 0
data modify storage relay:tmp who.item set from storage relay:tmp q[0]
data modify storage relay:bag due append from storage relay:tmp who
data remove storage relay:tmp q[0]
function relay:queue
