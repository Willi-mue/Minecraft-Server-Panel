# #v run.tmp (ticks) -> row.time and its difference to the record: row.sign, row.diff, row.color
scoreboard players operation #f run.tmp = #v run.tmp
function run:format_to {to: "run"}
data modify storage run:data row.time set from storage run:data run
data modify storage run:data row merge value {sign: "", diff: "", color: "white"}
$execute unless score #$(id) run.best matches 1.. run return 0
$function run:delta_of {id: "$(id)"}
execute if score #d run.tmp matches 0 run return run data modify storage run:data row merge value {sign: " ★", color: "gold"}
data modify storage run:data row merge value {sign: " +", color: "red"}
execute if score #d run.tmp matches ..-1 run data modify storage run:data row merge value {sign: " -", color: "green"}
data modify storage run:data row.diff set from storage run:data diff
