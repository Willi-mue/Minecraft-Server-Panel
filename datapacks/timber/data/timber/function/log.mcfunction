# As the player, at a log: fell it while the axe survives it
execute unless items entity @s weapon.mainhand *[minecraft:damage~{durability: {min: 2}}] run return 0
setblock ~ ~ ~ minecraft:air
scoreboard players add #felled timber.tmp 1
execute if items entity @s weapon.mainhand *[minecraft:unbreakable] run return 0
# Unbreaking as in the game: level n saves the durability n out of n + 1 times
scoreboard players set #roll timber.tmp 0
$execute if score #unbreaking timber.tmp matches 1.. store result score #roll timber.tmp run random value 0..$(unbreaking)
execute unless score #roll timber.tmp matches 0 run return 0
scoreboard players add #damage timber.tmp 1
execute store result storage timber:run damage int 1 run scoreboard players get #damage timber.tmp
function timber:wear with storage timber:run
