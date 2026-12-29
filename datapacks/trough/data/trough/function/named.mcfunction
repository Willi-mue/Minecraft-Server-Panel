# Is this block a barrel with the name of a trough?
execute if block ~ ~ ~ minecraft:barrel{CustomName: "Futtertrog"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "futtertrog"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "Trough"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "trough"} run return 1
return fail
