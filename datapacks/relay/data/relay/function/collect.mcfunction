# With a full inventory, loose items of the closed container were just dropped up here: take them along
$execute as @e[type=minecraft:item, distance=..6] run function relay:collect_one {to: "$(to)"}
