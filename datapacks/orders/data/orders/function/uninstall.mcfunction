# orders.due and orders.top stay: rewards of players who are offline
schedule clear orders:second
kill @e[type=minecraft:marker, tag=orders.barrel]
scoreboard objectives remove auftrag
scoreboard objectives remove order
scoreboard objectives remove orders.sum
scoreboard objectives remove orders.play
scoreboard objectives remove orders.in
scoreboard objectives remove orders.seen
scoreboard objectives remove orders.state
data remove storage orders:data overworld
data remove storage orders:data nether
data remove storage orders:data end
data remove storage orders:data pool
data remove storage orders:data pick
data remove storage orders:data goal
data remove storage orders:data players
data remove storage orders:data rest
data remove storage orders:data scan
data remove storage orders:data best
data remove storage orders:data me
data remove storage orders:data items
tellraw @s[scores={lang.de=0}] "Orders: the current one is dropped, rewards not picked up yet stay. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Server-Aufträge: Der laufende Auftrag ist weg, noch nicht abgeholte Belohnungen bleiben. Du kannst das Pack jetzt ausschalten."
