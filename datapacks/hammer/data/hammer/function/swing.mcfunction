# As the player, in the middle of the broken block
execute align xyz run tag @e[type=minecraft:item, dx=0, dy=0, dz=0] add hammer.seen
tag @e[type=minecraft:item, tag=hammer.at] remove hammer.at
execute store success score #iron hammer.tmp if items entity @s weapon.mainhand minecraft:iron_pickaxe
execute store success score #silk hammer.tmp if items entity @s weapon.mainhand *[minecraft:enchantments~[{enchantments: "minecraft:silk_touch"}]]
execute store result storage hammer:run unbreaking int 1 store result score #unbreaking hammer.tmp run data get entity @s SelectedItem.components."minecraft:enchantments"."minecraft:unbreaking"
execute store result score #damage hammer.tmp run data get entity @s SelectedItem.components."minecraft:damage"
# The 8 around it, in the plane of the side that was hit
execute if score #side hammer.tmp matches 1 positioned ~ ~ ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~ ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~-1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~-1 ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~-1 ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~1 ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 1 positioned ~ ~1 ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~ ~ ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~ ~ ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~-1 ~ ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~1 ~ ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~-1 ~ ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~-1 ~ ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~1 ~ ~-1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 2 positioned ~1 ~ ~1 run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~ ~-1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~ ~1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~-1 ~ ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~1 ~ ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~-1 ~-1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~-1 ~1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~1 ~-1 ~ run function hammer:block with storage hammer:run
execute if score #side hammer.tmp matches 3 positioned ~1 ~1 ~ run function hammer:block with storage hammer:run
