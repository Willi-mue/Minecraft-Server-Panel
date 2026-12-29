# As a player, at the eyes, looking straight ahead. Players close together share one wheel
execute if entity @e[tag=wheel.big, distance=..12] run return 0
execute if block ^ ^ ^1 #minecraft:replaceable if block ^ ^ ^2 #minecraft:replaceable if block ^ ^ ^3 #minecraft:replaceable positioned ^ ^0.1 ^4 if block ^ ^ ^ #minecraft:replaceable if block ^1.2 ^ ^ #minecraft:replaceable if block ^-1.2 ^ ^ #minecraft:replaceable if block ^ ^1.8 ^ #minecraft:replaceable if block ^ ^-1.3 ^ #minecraft:replaceable run return run function wheel:wheel/big
# No room (tunnel, forest): a small one close to the eyes
execute if entity @e[tag=wheel.small, distance=..2] run return 0
# A little lower: the name above it has to fit under the ceiling of a tunnel
execute positioned ^ ^-0.25 ^1.1 run function wheel:wheel/small
