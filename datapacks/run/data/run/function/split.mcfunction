# From the advancement rewards, as the player who was first
$advancement revoke @s only run:$(id)
execute unless score #phase run.state matches 1 run return 0
$execute if data storage run:data splits.$(id) run return 0
function run:format
$data modify storage run:data splits.$(id) set from storage run:data time
$tellraw @a[scores={lang.de=0}] [{text: "⚑ ", color: "gold"}, {text: "$(en)", color: "yellow"}, {text: " after ", color: "gray"}, {nbt: "time", storage: "run:data", color: "white"}, {text: " (", color: "gray"}, {selector: "@s", color: "gold"}, {text: ")", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "⚑ ", color: "gold"}, {text: "$(de)", color: "yellow"}, {text: " nach ", color: "gray"}, {nbt: "time", storage: "run:data", color: "white"}, {text: " (", color: "gray"}, {selector: "@s", color: "gold"}, {text: ")", color: "gray"}]
execute as @a at @s run playsound minecraft:entity.experience_orb.pickup master @s ~ ~ ~ 1 0.8
