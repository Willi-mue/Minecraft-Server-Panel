# As a player, from handicap:pick: 1 = new, 0 = already had it
$execute if score @s hc.$(id) matches 1.. run return 0
function handicap:count
execute if score #n hc.tmp >= #max hc.set run function handicap:make_room
scoreboard players add #seq hc.tmp 1
$scoreboard players operation @s hc.$(id) = #seq hc.tmp
$tellraw @a[scores={lang.de=0}] [{text: "✖ ", color: "red"}, {selector: "@s", color: "gold"}, {text: " now has: ", color: "gray"}, {text: "$(en)", color: "red"}, {text: " – $(ent)", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "✖ ", color: "red"}, {selector: "@s", color: "gold"}, {text: " hat jetzt: ", color: "gray"}, {text: "$(de)", color: "red"}, {text: " – $(det)", color: "gray"}]
execute at @s run playsound minecraft:entity.witch.celebrate master @s ~ ~ ~ 0.7 1
return 1
