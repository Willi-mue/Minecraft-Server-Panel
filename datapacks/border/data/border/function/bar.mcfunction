# Row in the list of the pack "run"
execute unless score #phase run.state matches 1..3 run return 0
execute unless score #size border.tmp matches 1.. run return 0
function run:hud/label {id: "border", pos: 3, en: [{text: "⬜ ", color: "aqua"}, {text: "Border", color: "white"}], de: [{text: "⬜ ", color: "aqua"}, {text: "Grenze", color: "white"}]}
function run:hud/value {id: "border", value: [{score: {name: "#size", objective: "border.tmp"}, color: "aqua", bold: true}, " m"]}
