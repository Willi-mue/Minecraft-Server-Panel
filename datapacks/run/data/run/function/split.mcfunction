# From the advancement rewards, as the player who was first
$advancement revoke @s only run:$(id)
execute unless score #phase run.state matches 1 run return 0
$execute if data storage run:data splits.$(id) run return 0
function run:format
$data modify storage run:data splits.$(id) set from storage run:data time
$scoreboard players operation #$(id) run.split = #ticks run.state
$function run:delta {id: "$(id)"}
$tellraw @a[scores={lang.de=0}] [{text: "⚑ ", color: "gold"}, {text: "$(en)", color: "yellow"}, {text: " after ", color: "gray"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}, {text: " (", color: "gray"}, {selector: "@s", color: "gold"}, {text: ")", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "⚑ ", color: "gold"}, {text: "$(de)", color: "yellow"}, {text: " nach ", color: "gray"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}, {text: " (", color: "gray"}, {selector: "@s", color: "gold"}, {text: ")", color: "gray"}]
title @a times 5 40 10
$title @a[scores={lang.de=0}] subtitle [{text: "⚑ ", color: "gold"}, {text: "$(en)  ", color: "yellow"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}]
$title @a[scores={lang.de=1}] subtitle [{text: "⚑ ", color: "gold"}, {text: "$(de)  ", color: "yellow"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}]
title @a title ""
execute at @s run particle minecraft:totem_of_undying ~ ~1 ~ 0.4 0.8 0.4 0.3 40
execute as @a at @s run playsound minecraft:entity.player.levelup master @s ~ ~ ~ 1 1.2
function run:hud/draw
