# As the player who clicked the target on an enchanting table: all XP goes into one bottle
advancement revoke @s only xpbottle:click
execute unless predicate xpbottle:sneaking run return 0
execute unless items entity @s weapon.mainhand minecraft:glass_bottle run return 0
function xpbottle:read
# shortcut: up to level 5000, the 32-bit scores overflow far above it; split the sums if ever needed
execute if score #level xpbottle.tmp matches 5001.. run return run title @s actionbar "XP: max. Level 5000"
execute if score #xp xpbottle.tmp matches ..0 run return run title @s actionbar "0 XP"
execute if entity @s[gamemode=!creative] run item modify entity @s weapon.mainhand xpbottle:minus_one
experience set @s 0 points
experience set @s 0 levels
execute store result storage xpbottle:tmp xp int 1 run scoreboard players get #xp xpbottle.tmp
execute store result storage xpbottle:tmp level int 1 run scoreboard players get #level xpbottle.tmp
function xpbottle:give with storage xpbottle:tmp
execute at @s run playsound minecraft:item.bottle.fill player @a ~ ~ ~ 1 1
execute at @s run playsound minecraft:block.enchantment_table.use player @a ~ ~ ~ 0.6 1.4
