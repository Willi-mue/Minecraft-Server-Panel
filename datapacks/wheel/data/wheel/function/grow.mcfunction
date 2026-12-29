# Client side animation from size 0 to the shape kept in `data`
execute as @e[tag=wheel.part] run data merge entity @s {start_interpolation: 0, interpolation_duration: 8}
execute as @e[tag=wheel.part] run data modify entity @s transformation set from entity @s data.shape
