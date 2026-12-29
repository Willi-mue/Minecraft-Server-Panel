# From border:check, as the player who got it first: {id, title}
$scoreboard players set #$(id) border.done 1
scoreboard players add #n border.tmp 1
function border:grow
$tellraw @a[scores={lang.de=0}] [{text: "⬜ ", color: "aqua"}, {selector: "@s", color: "gold"}, {text: ": ", color: "gray"}, {translate: "$(title)", color: "yellow"}, {text: ". The border grows to ", color: "gray"}, {score: {name: "#size", objective: "border.tmp"}, color: "white"}, {text: " blocks", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "⬜ ", color: "aqua"}, {selector: "@s", color: "gold"}, {text: ": ", color: "gray"}, {translate: "$(title)", color: "yellow"}, {text: ". Die Grenze wächst auf ", color: "gray"}, {score: {name: "#size", objective: "border.tmp"}, color: "white"}, {text: " Blöcke", color: "gray"}]
execute as @a at @s run playsound minecraft:block.beacon.power_select master @s ~ ~ ~ 1 1.4
