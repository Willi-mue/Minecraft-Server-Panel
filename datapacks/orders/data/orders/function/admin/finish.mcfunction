# Operators: the current order counts as done, with rewards
execute if score #on orders.state matches 1 run return run function orders:win
tellraw @s[scores={lang.de=0}] "Orders: none is running"
tellraw @s[scores={lang.de=1}] "Server-Aufträge: Gerade läuft keiner"
return fail
