# /trigger auftrag | order
scoreboard players set @s auftrag 0
scoreboard players set @s order 0
execute if score #on orders.state matches 1..2 run function orders:show_text with storage orders:data goal
