# Reached: the time, green or red against the record (#goal)
$function run:hud/label {id: "$(id)", pos: $(pos), en: [{text: "✔ ", color: "green"}, {text: "$(en)", color: "gray"}], de: [{text: "✔ ", color: "green"}, {text: "$(de)", color: "gray"}]}
$function run:hud/value {id: "$(id)", value: {nbt: "splits.$(id)", storage: "run:data", interpret: true, color: "white"}}
execute if score #goal run.tmp matches 0 run return 0
$execute if score #$(id) run.split <= #goal run.tmp run function run:hud/value {id: "$(id)", value: {nbt: "splits.$(id)", storage: "run:data", interpret: true, color: "green"}}
$execute if score #$(id) run.split > #goal run.tmp run function run:hud/value {id: "$(id)", value: {nbt: "splits.$(id)", storage: "run:data", interpret: true, color: "red"}}
