scoreboard players reset @s timber.wooden
scoreboard players reset @s timber.stone
scoreboard players reset @s timber.copper
scoreboard players reset @s timber.iron
scoreboard players reset @s timber.golden
scoreboard players reset @s timber.diamond
scoreboard players reset @s timber.netherite
execute unless entity @s[gamemode=survival] run return 0
execute unless predicate timber:sneaking run return 0
execute unless items entity @s weapon.mainhand #minecraft:axes run return 0
# The log that just dropped lies in the block it came from. Thrown items have a longer pickup delay.
execute at @s as @e[type=minecraft:item, distance=..8] if items entity @s contents #timber:logs at @s if block ~ ~ ~ #minecraft:replaceable run function timber:fresh
data remove storage timber:run id
execute at @s as @e[type=minecraft:item, tag=timber.fresh, distance=..8, sort=nearest, limit=1] at @s align xyz positioned ~0.5 ~0.5 ~0.5 run function timber:origin
tag @e[type=minecraft:item, tag=timber.fresh] remove timber.fresh
execute if data storage timber:run id at @e[type=minecraft:marker, tag=timber.new, limit=1] run function timber:fell with storage timber:run
kill @e[type=minecraft:marker, tag=timber.log]
kill @e[type=minecraft:marker, tag=timber.new]
