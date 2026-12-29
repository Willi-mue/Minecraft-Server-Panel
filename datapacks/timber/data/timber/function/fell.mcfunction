# As the player, at the middle of the broken log ($(id) = its block). First only look: a tree has leaves
# that grew there, nothing built against its trunk and at most 256 logs; else nothing is touched.
scoreboard players set #logs timber.tmp 0
scoreboard players set #leaves timber.tmp 0
scoreboard players set #built timber.tmp 0
$function timber:around {id: "$(id)"}
execute if score #leaves timber.tmp matches 0 run return 0
execute if score #built timber.tmp matches 1 run return run function timber:refuse {de: "Hier ist etwas an den Baum gebaut, er bleibt stehen.", en: "Something is built against this tree, it stays."}
execute if score #logs timber.tmp matches 257.. run return run function timber:refuse {de: "Zu viele Stämme auf einmal, der Baum bleibt stehen.", en: "Too many logs at once, the tree stays."}
# The axe
execute store result storage timber:run unbreaking int 1 store result score #unbreaking timber.tmp run data get entity @s SelectedItem.components."minecraft:enchantments"."minecraft:unbreaking"
execute store result score #damage timber.tmp run data get entity @s SelectedItem.components."minecraft:damage"
scoreboard players set #felled timber.tmp 0
execute at @e[type=minecraft:marker, tag=timber.log, sort=nearest] run function timber:log with storage timber:run
execute if score #felled timber.tmp matches 0 run return 0
# All logs drop here, in stacks
execute store result storage timber:run count int 1 run scoreboard players get #felled timber.tmp
function timber:drop with storage timber:run
playsound minecraft:block.wood.break block @a ~ ~ ~ 1 0.6
summon minecraft:marker ~ ~ ~ {Tags: ["timber.stump"]}
schedule function timber:decay 1t
