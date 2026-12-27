# Age -32768 = never despawns
summon minecraft:item ~ ~ ~ {Item: {id: "minecraft:stone", count: 1}, PickupDelay: 0s, Age: -32768s, Tags: ["onebag.new"]}
data modify entity @n[type=minecraft:item, tag=onebag.new] Item set from storage onebag:t g.i
tag @e[type=minecraft:item, tag=onebag.new] remove onebag.new
