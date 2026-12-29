# Same for a slab or stairs. #x #y #z: 1 = the point is in the upper half of the block on that axis
execute summon minecraft:marker run function wand:halves
execute if score #y wand.tmp matches 0 if block ~ ~ ~ #minecraft:slabs[type=bottom] run return 1
execute if score #y wand.tmp matches 1 if block ~ ~ ~ #minecraft:slabs[type=top] run return 1
execute if block ~ ~ ~ #minecraft:slabs run return 0
execute if score #y wand.tmp matches 0 if block ~ ~ ~ #minecraft:stairs[half=bottom] run return 1
execute if score #y wand.tmp matches 1 if block ~ ~ ~ #minecraft:stairs[half=top] run return 1
# The other half of stairs. #b = in the back half, #l = in the left half, seen in the direction they face
scoreboard players set #b wand.tmp 0
scoreboard players set #l wand.tmp 0
execute if block ~ ~ ~ #minecraft:stairs[facing=north] if score #z wand.tmp matches 0 run scoreboard players set #b wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=north] if score #x wand.tmp matches 0 run scoreboard players set #l wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=east] if score #x wand.tmp matches 1 run scoreboard players set #b wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=east] if score #z wand.tmp matches 0 run scoreboard players set #l wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=south] if score #z wand.tmp matches 1 run scoreboard players set #b wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=south] if score #x wand.tmp matches 1 run scoreboard players set #l wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=west] if score #x wand.tmp matches 0 run scoreboard players set #b wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[facing=west] if score #z wand.tmp matches 1 run scoreboard players set #l wand.tmp 1
execute if block ~ ~ ~ #minecraft:stairs[shape=straight] run return run scoreboard players get #b wand.tmp
execute if block ~ ~ ~ #minecraft:stairs[shape=inner_left] if score #l wand.tmp matches 1 run return 1
execute if block ~ ~ ~ #minecraft:stairs[shape=inner_right] if score #l wand.tmp matches 0 run return 1
execute if block ~ ~ ~ #minecraft:stairs[shape=outer_left] if score #l wand.tmp matches 0 run return 0
execute if block ~ ~ ~ #minecraft:stairs[shape=outer_right] if score #l wand.tmp matches 1 run return 0
return run scoreboard players get #b wand.tmp
