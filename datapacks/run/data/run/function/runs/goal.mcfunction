$execute unless data storage run:data row.t.$(id) run return 0
$execute store result score #v run.tmp run data get storage run:data row.t.$(id)
$function run:runs/time {id: "$(id)"}
$data modify storage run:data row merge value {goal_en: "$(en)", goal_de: "$(de)"}
function run:runs/line with storage run:data row
