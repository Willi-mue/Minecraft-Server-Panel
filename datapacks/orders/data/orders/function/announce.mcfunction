# Once per player and week, also for those who join later
scoreboard players operation @s orders.seen = #week orders.state
execute if score #on orders.state matches 1 run function orders:announce_text with storage orders:data goal
