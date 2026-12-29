# Ten minutes online this week: in for the reward, also when the order is already done
function orders:name
function orders:join with storage orders:data me
execute if score #on orders.state matches 2 run scoreboard players add @s orders.due 1
