function run:clear
function run:hud/clear
scoreboard players set #phase run.state 1
function run:hold/end
effect give @a minecraft:instant_health 1 10 true
effect give @a minecraft:saturation 1 10 true
# Other packs hook in here (data/run/tags/function/start.json)
function #run:start
title @a times 5 30 10
title @a[scores={lang.de=0}] subtitle {text: "Defeat the ender dragon", color: "gray"}
title @a[scores={lang.de=1}] subtitle {text: "Besiegt den Enderdrachen", color: "gray"}
title @a title {text: "GO!", color: "green", bold: true}
execute as @a at @s run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 2
execute as @a at @s run playsound minecraft:entity.ender_dragon.growl master @s ~ ~ ~ 0.4 1.2
function run:hud/draw
