# As a player, from handicap:pick: 1 = given, 0 = has it, or had it before (only while #fresh is 1)
$execute if score @s hc.$(id) matches 1.. run return 0
$execute if score #fresh hc.tmp matches 1 if score @s hc.$(id) matches ..-1 run return 0
function handicap:count
execute if score #n hc.tmp >= #max hc.set run function handicap:make_room
scoreboard players add #seq hc.tmp 1
$scoreboard players operation @s hc.$(id) = #seq hc.tmp
$tellraw @a[scores={lang.de=0}] [{text: "✖ ", color: "red"}, {selector: "@s", color: "gold"}, {text: " now has: ", color: "gray"}, {text: "$(en)", color: "red"}, {text: " – $(ent)", color: "gray"}]
$tellraw @a[scores={lang.de=1}] [{text: "✖ ", color: "red"}, {selector: "@s", color: "gold"}, {text: " hat jetzt: ", color: "gray"}, {text: "$(de)", color: "red"}, {text: " – $(det)", color: "gray"}]
# handicap:clock skips players in creative mode
tellraw @s[gamemode=creative, scores={lang.de=0}] {text: "  Most handicaps do nothing in creative mode.", color: "gray"}
tellraw @s[gamemode=creative, scores={lang.de=1}] {text: "  Im Kreativmodus wirken die meisten Handicaps nicht.", color: "gray"}
execute at @s run playsound minecraft:entity.witch.celebrate master @s ~ ~ ~ 0.7 1
# A fresh start for the counting ones
scoreboard players set @s hc.jumps 0
scoreboard players set @s hc.cave 0
scoreboard players set @s hc.still 0
$advancement grant @s only server:handicap/all $(id)
return 1
