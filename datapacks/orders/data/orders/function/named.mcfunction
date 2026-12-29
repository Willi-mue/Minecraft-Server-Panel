# Is this block a barrel for orders?
execute if block ~ ~ ~ minecraft:barrel{CustomName: "Auftrag"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "auftrag"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "Order"} run return 1
execute if block ~ ~ ~ minecraft:barrel{CustomName: "order"} run return 1
return fail
