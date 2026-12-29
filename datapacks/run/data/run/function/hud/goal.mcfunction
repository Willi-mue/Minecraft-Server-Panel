scoreboard players set #goal run.tmp 0
$execute if score #$(id) run.best matches 1.. run scoreboard players operation #goal run.tmp = #$(id) run.best
$execute if data storage run:data splits.$(id) run return run function run:hud/done {id: "$(id)", pos: $(pos), en: "$(en)", de: "$(de)"}
$execute if data storage run:data {next: "$(id)"} run function run:hud/label {id: "$(id)", pos: $(pos), en: [{text: "➜ ", color: "gold"}, {text: "$(en)", color: "white"}], de: [{text: "➜ ", color: "gold"}, {text: "$(de)", color: "white"}]}
$execute unless data storage run:data {next: "$(id)"} run function run:hud/label {id: "$(id)", pos: $(pos), en: {text: "• $(en)", color: "dark_gray"}, de: {text: "• $(de)", color: "dark_gray"}}
# The record's time here; at the next goal green while still faster, then red
$execute if score #goal run.tmp matches 0 run return run function run:hud/value {id: "$(id)", value: {text: ""}}
scoreboard players operation #f run.tmp = #goal run.tmp
function run:format_to {to: "target"}
$function run:hud/value {id: "$(id)", value: {nbt: "target", storage: "run:data", interpret: true, color: "dark_gray"}}
$execute if data storage run:data {next: "$(id)"} if score #ticks run.state <= #goal run.tmp run function run:hud/value {id: "$(id)", value: [{text: "★ ", color: "green"}, {nbt: "target", storage: "run:data", interpret: true}]}
$execute if data storage run:data {next: "$(id)"} if score #ticks run.state > #goal run.tmp run function run:hud/value {id: "$(id)", value: [{text: "★ ", color: "red"}, {nbt: "target", storage: "run:data", interpret: true}]}
