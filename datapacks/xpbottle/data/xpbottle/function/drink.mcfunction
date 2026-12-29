# As the player, the moment a filled bottle is empty; the game does not say which hand drank it. So
# both hands are emptied and both amounts paid out: nothing lost, nothing twice.
advancement revoke @s only xpbottle:drink
execute store result score #a xpbottle.tmp run data get entity @s SelectedItem.components."minecraft:custom_data".xpbottle.xp
execute store result score #b xpbottle.tmp run data get entity @s equipment.offhand.components."minecraft:custom_data".xpbottle.xp
execute if score #a xpbottle.tmp matches 1.. run item replace entity @s weapon.mainhand with minecraft:glass_bottle
execute if score #b xpbottle.tmp matches 1.. run item replace entity @s weapon.offhand with minecraft:glass_bottle
scoreboard players operation #a xpbottle.tmp += #b xpbottle.tmp
execute if score #a xpbottle.tmp matches ..0 run return 0
execute store result storage xpbottle:tmp xp int 1 run scoreboard players get #a xpbottle.tmp
execute store result score #level xpbottle.tmp run experience query @s levels
execute if score #level xpbottle.tmp matches ..5000 run function xpbottle:add
execute if score #level xpbottle.tmp matches 5001.. run function xpbottle:add_vanilla with storage xpbottle:tmp
title @s actionbar [{text: "+", color: "green"}, {score: {name: "#a", objective: "xpbottle.tmp"}}, " XP"]
execute at @s run playsound minecraft:entity.player.levelup player @a ~ ~ ~ 0.7 1.2
