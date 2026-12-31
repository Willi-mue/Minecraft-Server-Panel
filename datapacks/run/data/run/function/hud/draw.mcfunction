# The list at the right edge: time, goals, then a row per challenge pack (they call hud/label + hud/left).
# Two objectives, because the sidebar can only differ per team colour: German = team run.de (looks like
# no team). Players who are in another team see the English list.
team add run.de
team modify run.de color white
team modify run.de seeFriendlyInvisibles false
execute as @a[team=run.de, scores={lang.de=0}] run team leave @s
execute as @a[team=, scores={lang.de=1}] run team join run.de
scoreboard objectives setdisplay sidebar run.hud
scoreboard objectives setdisplay sidebar.team.white run.hud.de
function run:format
function run:hud/label {id: "time", pos: 17, en: {text: "Time", color: "yellow"}, de: {text: "Zeit", color: "yellow"}}
function run:hud/value {id: "time", value: {nbt: "time", storage: "run:data", interpret: true, color: "gold", bold: true}}
execute if score #phase run.state matches 2 run function run:hud/value {id: "time", value: [{text: "⏸ ", color: "gray"}, {nbt: "time", storage: "run:data", interpret: true}]}
function run:hud/gap {id: "gap1", pos: 16}
# The next goal; whoever is in the End only needs the dragon. Iron and fortress can be skipped
data modify storage run:data next set value "end"
execute unless data storage run:data splits.stronghold run data modify storage run:data next set value "stronghold"
execute unless data storage run:data splits.blaze run data modify storage run:data next set value "blaze"
execute unless data storage run:data splits.fortress unless data storage run:data splits.blaze run data modify storage run:data next set value "fortress"
execute unless data storage run:data splits.nether run data modify storage run:data next set value "nether"
execute unless data storage run:data splits.iron unless data storage run:data splits.nether run data modify storage run:data next set value "iron"
execute if data storage run:data splits.end run data modify storage run:data next set value "dragon"
function run:hud/goal {id: "iron", pos: 15, en: "Iron", de: "Eisen"}
function run:hud/goal {id: "nether", pos: 14, en: "Nether", de: "Nether"}
function run:hud/goal {id: "fortress", pos: 13, en: "Nether fortress", de: "Netherfestung"}
function run:hud/goal {id: "blaze", pos: 12, en: "Blaze rod", de: "Lohenrute"}
function run:hud/goal {id: "stronghold", pos: 11, en: "Stronghold", de: "Endportal-Festung"}
function run:hud/goal {id: "end", pos: 10, en: "The End", de: "Das Ende"}
function run:hud/goal {id: "dragon", pos: 9, en: "Ender dragon", de: "Enderdrache"}
# With all 5 packs this fills the 15 rows the game shows
scoreboard players set #rows run.tmp 0
execute if score hud.lives run.hud matches 1.. run scoreboard players set #rows run.tmp 1
execute if score hud.handicap run.hud matches 1.. run scoreboard players set #rows run.tmp 1
execute if score hud.wheel run.hud matches 1.. run scoreboard players set #rows run.tmp 1
execute if score hud.relay run.hud matches 1.. run scoreboard players set #rows run.tmp 1
execute if score hud.border run.hud matches 1.. run scoreboard players set #rows run.tmp 1
execute if score #rows run.tmp matches 1 run function run:hud/gap {id: "gap2", pos: 8}
