execute if function orders:named align xyz positioned ~0.5 ~0.5 ~0.5 run return run function orders:mark
scoreboard players remove #steps orders.state 1
execute if score #steps orders.state matches 1.. positioned ^ ^ ^0.05 run function orders:ray
