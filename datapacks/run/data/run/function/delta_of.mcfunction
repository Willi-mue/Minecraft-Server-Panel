# #v run.tmp (ticks) against the record's time for <id> -> run:data delta (text; missing without a record)
data remove storage run:data delta
$execute unless score #$(id) run.best matches 1.. run return 0
scoreboard players operation #d run.tmp = #v run.tmp
$scoreboard players operation #d run.tmp -= #$(id) run.best
scoreboard players operation #f run.tmp = #d run.tmp
execute if score #d run.tmp matches ..-1 run scoreboard players operation #f run.tmp *= #-1 run.tmp
function run:format_to {to: "diff"}
execute if score #d run.tmp matches ..-1 run data modify storage run:data delta set value {text: " -", color: "green", extra: [{nbt: "diff", storage: "run:data", interpret: true}]}
execute if score #d run.tmp matches 0.. run data modify storage run:data delta set value {text: " +", color: "red", extra: [{nbt: "diff", storage: "run:data", interpret: true}]}
