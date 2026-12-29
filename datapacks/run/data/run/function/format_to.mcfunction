# #f run.tmp (ticks) -> run:data <to> "h:mm:ss"
$data modify storage run:data t.to set value "$(to)"
scoreboard players operation #s run.tmp = #f run.tmp
scoreboard players operation #s run.tmp /= #20 run.tmp
scoreboard players operation #m run.tmp = #s run.tmp
scoreboard players operation #m run.tmp /= #60 run.tmp
scoreboard players operation #s run.tmp %= #60 run.tmp
scoreboard players operation #h run.tmp = #m run.tmp
scoreboard players operation #h run.tmp /= #60 run.tmp
execute store result storage run:data t.h int 1 run scoreboard players get #h run.tmp
scoreboard players operation #m run.tmp %= #60 run.tmp
scoreboard players operation #x run.tmp = #m run.tmp
execute store result storage run:data t.m1 int 1 run scoreboard players operation #x run.tmp /= #10 run.tmp
execute store result storage run:data t.m2 int 1 run scoreboard players operation #m run.tmp %= #10 run.tmp
scoreboard players operation #x run.tmp = #s run.tmp
execute store result storage run:data t.s1 int 1 run scoreboard players operation #x run.tmp /= #10 run.tmp
execute store result storage run:data t.s2 int 1 run scoreboard players operation #s run.tmp %= #10 run.tmp
function run:join with storage run:data t
