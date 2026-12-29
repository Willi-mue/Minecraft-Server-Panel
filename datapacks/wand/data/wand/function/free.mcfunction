# 1 = a block may be placed here
execute unless block ~ ~ ~ #minecraft:replaceable run return 0
execute if block ~ ~ ~ minecraft:snow unless block ~ ~ ~ minecraft:snow[layers=1] run return 0
execute align xyz if entity @e[type=!minecraft:player, type=!#wand:ignored, dx=0, dy=0, dz=0] run return 0
execute align xyz if entity @a[gamemode=!spectator, dx=0, dy=0, dz=0] run return 0
execute if score #border wand.tmp matches 0 run return 1
execute summon minecraft:marker run function wand:read
scoreboard players add #x wand.tmp 1
scoreboard players add #z wand.tmp 1
execute if score #x wand.tmp > #x1 wand.tmp run return 0
execute if score #z wand.tmp > #z1 wand.tmp run return 0
scoreboard players remove #x wand.tmp 2
scoreboard players remove #z wand.tmp 2
execute if score #x wand.tmp < #x0 wand.tmp run return 0
execute if score #z wand.tmp < #z0 wand.tmp run return 0
return 1
