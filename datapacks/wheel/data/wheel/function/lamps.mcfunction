$execute as @e[tag=wheel.bulb$(on)] run data modify entity @s block_state set value "minecraft:sea_lantern"
$execute as @e[tag=wheel.bulb$(off)] run data modify entity @s block_state set value "minecraft:red_concrete"
