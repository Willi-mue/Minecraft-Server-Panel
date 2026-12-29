# As the player, in the middle of the clicked block. Counts the plain items (nothing renamed or with
# data of its own), builds at most that many and at most 64, then takes away exactly what was built
$execute unless block ~ ~ ~ $(id) run return run function wand:say {en: "The wand cannot build with this block", de: "Mit diesem Block baut der Stab nicht"}
scoreboard players set #left wand.tmp 64
$execute if entity @s[gamemode=survival] store result score #left wand.tmp run clear @s $(id)[!minecraft:custom_data,!minecraft:custom_name,!minecraft:block_state,!minecraft:block_entity_data,!minecraft:container,minecraft:lore=[],minecraft:enchantments={}] 0
execute if score #left wand.tmp matches ..0 run return run function wand:say {en: "No blocks of this kind in your inventory", de: "Keine solchen Blöcke im Inventar"}
execute if score #left wand.tmp matches 65.. run scoreboard players set #left wand.tmp 64
scoreboard players operation #built wand.tmp = #left wand.tmp
function wand:border
summon minecraft:marker ~ ~ ~ {Tags: ["wand.cell", "wand.next"]}
function wand:wave
kill @e[type=minecraft:marker, tag=wand.cell]
scoreboard players operation #built wand.tmp -= #left wand.tmp
execute if score #built wand.tmp matches ..0 run return 0
execute store result storage wand:tmp row.count int 1 run scoreboard players get #built wand.tmp
execute if entity @s[gamemode=survival] run function wand:pay with storage wand:tmp row
title @s actionbar [{text: "+", color: "green"}, {score: {name: "#built", objective: "wand.tmp"}}]
playsound minecraft:block.stone.place block @a ~ ~ ~ 1 0.9
