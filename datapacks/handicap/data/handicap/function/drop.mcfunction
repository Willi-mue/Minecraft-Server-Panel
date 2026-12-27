# As and at a player: the item in {slot} falls to the ground, {delay} ticks until it can be picked up
$summon minecraft:item ~ ~1 ~ {Item: {id: "minecraft:stone", count: 1}, PickupDelay: $(delay)s, Tags: ["hc.drop"]}
$item replace entity @n[type=minecraft:item, tag=hc.drop] contents from entity @s $(slot)
$item replace entity @s $(slot) with minecraft:air
tag @e[type=minecraft:item, tag=hc.drop] remove hc.drop
playsound minecraft:entity.item.pickup master @s ~ ~ ~ 1 0.6
