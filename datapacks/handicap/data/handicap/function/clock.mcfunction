# Once per second
scoreboard players set #tick hc.tmp 0
execute as @a run function handicap:attributes
execute store result score #active hc.tmp run function handicap:active
execute if score #active hc.tmp matches 0 run return 0
execute unless entity @a run return 0
execute as @a[gamemode=!spectator, gamemode=!creative] at @s run function handicap:second
scoreboard players remove #left hc.tmp 1
execute if score #left hc.tmp matches ..0 run function handicap:roll
# Every 2 seconds: it stays on for 3, and short messages of other packs get their moment
scoreboard players operation #c hc.tmp = #left hc.tmp
scoreboard players operation #c hc.tmp %= #2 hc.tmp
execute if score #c hc.tmp matches 0 as @a[gamemode=!spectator] run function handicap:bar
# Row in the list of the pack "run": time until the next roll
function run:hud/label {id: "handicap", pos: 6, en: {text: "Handicap", color: "red"}, de: {text: "Handicap", color: "red"}}
function run:hud/left {id: "handicap", of: "#left hc.tmp"}
