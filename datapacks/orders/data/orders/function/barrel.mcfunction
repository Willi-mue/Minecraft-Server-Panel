# As the marker of a barrel: gone with it
execute unless function orders:named run return run kill @s
execute if score #on orders.state matches 1 run function orders:collect with storage orders:data goal
