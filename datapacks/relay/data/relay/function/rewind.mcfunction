# A full turn from now on
scoreboard players operation #left relay.tmp = #minutes relay.set
scoreboard players operation #left relay.tmp *= #60 relay.tmp
function run:hud/left {id: "relay", of: "#left relay.tmp"}
