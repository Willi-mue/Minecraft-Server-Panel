# As the player who just opened a barrel for orders: find it along the line of sight
advancement revoke @s only orders:opened
execute at @s run function orders:name
scoreboard players set #steps orders.state 140
execute at @s anchored eyes positioned ^ ^ ^ run function orders:ray
execute if score #on orders.state matches 1 run function orders:progress with storage orders:data goal
execute if score #on orders.state matches 2 run title @s[scores={lang.de=0}] actionbar "This week's order is done"
execute if score #on orders.state matches 2 run title @s[scores={lang.de=1}] actionbar "Der Auftrag dieser Woche ist geschafft"
