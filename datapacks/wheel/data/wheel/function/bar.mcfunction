# Row in the list of the pack "run": the running event, else the time until the next spin
execute if score #now wheel.tmp matches 1.. run return run function wheel:bar_event with storage wheel:tmp now
execute if score #active wheel.tmp matches 0 run return 0
function run:hud/label {id: "wheel", pos: 5, en: {text: "Wheel of fortune", color: "yellow"}, de: {text: "Glücksrad", color: "yellow"}}
function run:hud/left {id: "wheel", of: "#left wheel.tmp"}
