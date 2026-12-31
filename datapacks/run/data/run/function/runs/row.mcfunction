# The last run in the list, then the one before it
execute unless data storage run:data list[0] run return 0
execute if score #left run.tmp matches 0 run return 0
data modify storage run:data row set from storage run:data list[-1]
data remove storage run:data list[-1]
data modify storage run:data row.en set value [{text: "Goals", color: "gold"}]
data modify storage run:data row.de set value [{text: "Zwischenzeiten", color: "gold"}]
function run:runs/goal {id: "iron", en: "Iron", de: "Eisen"}
function run:runs/goal {id: "nether", en: "Nether", de: "Nether"}
function run:runs/goal {id: "fortress", en: "Nether fortress", de: "Netherfestung"}
function run:runs/goal {id: "blaze", en: "Blaze rod", de: "Lohenrute"}
function run:runs/goal {id: "stronghold", en: "Stronghold", de: "Festung mit Endportal"}
function run:runs/goal {id: "end", en: "The End", de: "Das Ende"}
function run:runs/goal {id: "dragon", en: "Ender dragon", de: "Enderdrache"}
execute store result storage run:data row.n int 1 run scoreboard players get #n run.tmp
execute store result score #v run.tmp run data get storage run:data row.ticks
function run:runs/time {id: "dragon"}
execute if data storage run:data {row: {won: 1b}} run function run:runs/won with storage run:data row
execute if data storage run:data {row: {won: 0b}} run function run:runs/lost with storage run:data row
scoreboard players remove #n run.tmp 1
scoreboard players remove #left run.tmp 1
function run:runs/row
