# Row in the list of the pack "run"
scoreboard players set #tick lives.tmp 0
execute unless score #phase run.state matches 1..3 run return 0
function run:hud/label {id: "lives", pos: 7, en: [{text: "❤ ", color: "red"}, {text: "Lives", color: "white"}], de: [{text: "❤ ", color: "red"}, {text: "Leben", color: "white"}]}
data modify storage lives:tmp color set value "green"
execute if score #lives lives.tmp matches ..5 run data modify storage lives:tmp color set value "yellow"
execute if score #lives lives.tmp matches ..2 run data modify storage lives:tmp color set value "red"
function lives:bar_value with storage lives:tmp
