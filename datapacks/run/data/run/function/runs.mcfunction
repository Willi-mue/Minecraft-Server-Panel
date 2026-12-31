# As a player: the last 10 finished runs, newest first, against the record; hover a line for its goals
tellraw @s[scores={lang.de=0}] [{text: "⚔ ", color: "gold"}, {text: "Last runs", color: "yellow"}, {text: " (hover for the goals)", color: "gray"}]
tellraw @s[scores={lang.de=1}] [{text: "⚔ ", color: "gold"}, {text: "Letzte Runs", color: "yellow"}, {text: " (Maus darüber: Zwischenzeiten)", color: "gray"}]
data modify storage run:data list set value []
data modify storage run:data list set from storage run:data runs
execute store result score #n run.tmp run data get storage run:data list
scoreboard players set #left run.tmp 10
function run:runs/row
data remove storage run:data list
data remove storage run:data row
