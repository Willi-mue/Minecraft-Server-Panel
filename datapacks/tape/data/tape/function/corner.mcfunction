# In the clicked block
execute store result score #dim tape.tmp run function tape:dim
execute align xyz summon minecraft:marker run function tape:read
execute if score @s tape.state matches 1 run return run function tape:second_corner
scoreboard players set @s tape.state 1
scoreboard players operation @s tape.dim = #dim tape.tmp
scoreboard players operation @s tape.x1 = #x tape.tmp
scoreboard players operation @s tape.y1 = #y tape.tmp
scoreboard players operation @s tape.z1 = #z tape.tmp
function tape:outline
title @s[scores={lang.de=0}] actionbar [{text: "Corner 1: ", color: "yellow"}, {score: {name: "#x", objective: "tape.tmp"}}, " ", {score: {name: "#y", objective: "tape.tmp"}}, " ", {score: {name: "#z", objective: "tape.tmp"}}, {text: "  Now click corner 2", color: "gray"}]
title @s[scores={lang.de=1}] actionbar [{text: "Ecke 1: ", color: "yellow"}, {score: {name: "#x", objective: "tape.tmp"}}, " ", {score: {name: "#y", objective: "tape.tmp"}}, " ", {score: {name: "#z", objective: "tape.tmp"}}, {text: "  Jetzt Ecke 2 anklicken", color: "gray"}]
