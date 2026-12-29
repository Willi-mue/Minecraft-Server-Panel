# Minecraft tramples farmland at the moment somebody lands on it, and nothing can stop that. So while somebody
# falls near a scarecrow, the farmland just below them is a dirt path: just as high, but it cannot be trampled.
# Right after the landing it is farmland again, with the same moisture. Crops stay untouched ("strict" = no block
# updates; the tag supports_crops lets them survive an update from a neighbour meanwhile).
# Two blocks more than the promised 16: whoever falls is above or beside the block they land on.
scoreboard players remove @e[type=minecraft:marker, tag=scarecrow.soil] scarecrow.soft 1
execute at @e[type=minecraft:armor_stand, tag=scarecrow.on] as @e[type=!#scarecrow:light, distance=..18, predicate=scarecrow:falling] at @s run function scarecrow:soften
execute as @e[type=minecraft:marker, tag=scarecrow.soil] unless score @s scarecrow.soft matches 1.. at @s run function scarecrow:restore with entity @s data
