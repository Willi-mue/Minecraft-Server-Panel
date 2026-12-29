scoreboard players reset @s hammer.iron
scoreboard players reset @s hammer.diamond
scoreboard players reset @s hammer.netherite
execute unless entity @s[gamemode=survival] run return 0
execute if predicate hammer:sneaking run return 0
execute unless items entity @s weapon.mainhand #minecraft:pickaxes[minecraft:custom_data~{hammer: true}] run return 0
# The broken block is gone, but what it dropped a moment ago lies in its place: the one on the line of sight
execute anchored eyes positioned ^ ^ ^ summon minecraft:marker run function hammer:look
scoreboard players set #best hammer.tmp 313
execute as @e[type=minecraft:item, tag=!hammer.seen, distance=..10, sort=nearest] if function hammer:fresh run function hammer:aim
execute as @e[type=minecraft:item, tag=hammer.at, limit=1] store success score #hard hammer.tmp if items entity @s contents #hammer:hard
execute at @e[type=minecraft:item, tag=hammer.at, limit=1] align xyz positioned ~0.5 ~0.5 ~0.5 run function hammer:swing
