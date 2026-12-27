# As and at the receiver: into the first free slot, else on the ground. 1 = done
function relay:hold
execute unless entity @n[type=minecraft:item_display, tag=relay.hold, distance=..4] run return 0
data modify entity @n[type=minecraft:item_display, tag=relay.hold] item set from storage relay:bag due[0].item
execute unless items entity @s container.0 * run return run function relay:deliver_slot {slot: "container.0"}
execute unless items entity @s container.1 * run return run function relay:deliver_slot {slot: "container.1"}
execute unless items entity @s container.2 * run return run function relay:deliver_slot {slot: "container.2"}
execute unless items entity @s container.3 * run return run function relay:deliver_slot {slot: "container.3"}
execute unless items entity @s container.4 * run return run function relay:deliver_slot {slot: "container.4"}
execute unless items entity @s container.5 * run return run function relay:deliver_slot {slot: "container.5"}
execute unless items entity @s container.6 * run return run function relay:deliver_slot {slot: "container.6"}
execute unless items entity @s container.7 * run return run function relay:deliver_slot {slot: "container.7"}
execute unless items entity @s container.8 * run return run function relay:deliver_slot {slot: "container.8"}
execute unless items entity @s container.9 * run return run function relay:deliver_slot {slot: "container.9"}
execute unless items entity @s container.10 * run return run function relay:deliver_slot {slot: "container.10"}
execute unless items entity @s container.11 * run return run function relay:deliver_slot {slot: "container.11"}
execute unless items entity @s container.12 * run return run function relay:deliver_slot {slot: "container.12"}
execute unless items entity @s container.13 * run return run function relay:deliver_slot {slot: "container.13"}
execute unless items entity @s container.14 * run return run function relay:deliver_slot {slot: "container.14"}
execute unless items entity @s container.15 * run return run function relay:deliver_slot {slot: "container.15"}
execute unless items entity @s container.16 * run return run function relay:deliver_slot {slot: "container.16"}
execute unless items entity @s container.17 * run return run function relay:deliver_slot {slot: "container.17"}
execute unless items entity @s container.18 * run return run function relay:deliver_slot {slot: "container.18"}
execute unless items entity @s container.19 * run return run function relay:deliver_slot {slot: "container.19"}
execute unless items entity @s container.20 * run return run function relay:deliver_slot {slot: "container.20"}
execute unless items entity @s container.21 * run return run function relay:deliver_slot {slot: "container.21"}
execute unless items entity @s container.22 * run return run function relay:deliver_slot {slot: "container.22"}
execute unless items entity @s container.23 * run return run function relay:deliver_slot {slot: "container.23"}
execute unless items entity @s container.24 * run return run function relay:deliver_slot {slot: "container.24"}
execute unless items entity @s container.25 * run return run function relay:deliver_slot {slot: "container.25"}
execute unless items entity @s container.26 * run return run function relay:deliver_slot {slot: "container.26"}
execute unless items entity @s container.27 * run return run function relay:deliver_slot {slot: "container.27"}
execute unless items entity @s container.28 * run return run function relay:deliver_slot {slot: "container.28"}
execute unless items entity @s container.29 * run return run function relay:deliver_slot {slot: "container.29"}
execute unless items entity @s container.30 * run return run function relay:deliver_slot {slot: "container.30"}
execute unless items entity @s container.31 * run return run function relay:deliver_slot {slot: "container.31"}
execute unless items entity @s container.32 * run return run function relay:deliver_slot {slot: "container.32"}
execute unless items entity @s container.33 * run return run function relay:deliver_slot {slot: "container.33"}
execute unless items entity @s container.34 * run return run function relay:deliver_slot {slot: "container.34"}
execute unless items entity @s container.35 * run return run function relay:deliver_slot {slot: "container.35"}
summon minecraft:item ~ ~ ~ {Item: {id: "minecraft:stone", count: 1}, Age: -32768s, Invulnerable: 1b, Tags: ["relay.drop"]}
execute unless entity @n[type=minecraft:item, tag=relay.drop, distance=..4] run return 0
data modify entity @n[type=minecraft:item, tag=relay.drop] Item set from storage relay:bag due[0].item
# Own items: nobody else can pick them up
execute if data storage relay:bag due[0].owner run data modify entity @n[type=minecraft:item, tag=relay.drop] Owner set from storage relay:bag due[0].owner
tag @e[type=minecraft:item, tag=relay.drop] remove relay.drop
return 1
