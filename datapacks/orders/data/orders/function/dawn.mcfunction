scoreboard players remove #days orders.state 1
execute if score #days orders.state matches 1.. run return 0
execute if score #on orders.state matches 1 run function orders:missed with storage orders:data goal
scoreboard players set #on orders.state 0
