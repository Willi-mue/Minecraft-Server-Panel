# Operators: days per order, from the next one on: /function orders:admin/length {days: 7}
$scoreboard players set #len orders.state $(days)
execute if score #len orders.state matches ..0 run scoreboard players set #len orders.state 1
tellraw @s[scores={lang.de=0}] [{text: "Orders: days per order, from the next one on: "}, {score: {name: "#len", objective: "orders.state"}, color: "white"}]
tellraw @s[scores={lang.de=1}] [{text: "Server-Aufträge: Tage pro Auftrag, ab dem nächsten: "}, {score: {name: "#len", objective: "orders.state"}, color: "white"}]
