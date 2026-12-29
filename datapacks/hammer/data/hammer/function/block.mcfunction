# As the player, at one of the 8 blocks: break it if this pickaxe can, while the hammer survives it
execute unless block ~ ~ ~ #hammer:blocks run return 0
execute if score #hard hammer.tmp matches 0 if block ~ ~ ~ #hammer:hard run return 0
execute if score #iron hammer.tmp matches 1 if block ~ ~ ~ #minecraft:incorrect_for_iron_tool run return 0
execute unless items entity @s weapon.mainhand *[minecraft:damage~{durability: {min: 2}}] unless items entity @s weapon.mainhand *[minecraft:unbreakable] run return 0
execute store success score #water hammer.tmp if block ~ ~ ~ #hammer:blocks[waterlogged=true]
# What this tool gets out of it. "destroy" adds sound, particles and an ore's XP, but also drops as if mined
# without enchantments: those are removed. Silk Touch gets no XP from ores.
loot spawn ~ ~ ~ mine ~ ~ ~ mainhand
execute align xyz run tag @e[type=minecraft:item, dx=0, dy=0, dz=0] add hammer.seen
execute if score #silk hammer.tmp matches 1 if block ~ ~ ~ #hammer:ores run setblock ~ ~ ~ minecraft:air
execute unless block ~ ~ ~ minecraft:air run setblock ~ ~ ~ minecraft:air destroy
execute align xyz run kill @e[type=minecraft:item, tag=!hammer.seen, dx=0, dy=0, dz=0]
execute if score #water hammer.tmp matches 1 run setblock ~ ~ ~ minecraft:water
execute if items entity @s weapon.mainhand *[minecraft:unbreakable] run return 0
# Unbreaking as in the game: level n saves the durability n out of n + 1 times
scoreboard players set #roll hammer.tmp 0
$execute if score #unbreaking hammer.tmp matches 1.. store result score #roll hammer.tmp run random value 0..$(unbreaking)
execute unless score #roll hammer.tmp matches 0 run return 0
scoreboard players add #damage hammer.tmp 1
execute store result storage hammer:run damage int 1 run scoreboard players get #damage hammer.tmp
function hammer:wear with storage hammer:run
