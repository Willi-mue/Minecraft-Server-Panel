# Right side of a row = the seconds in the score <of>, as m:ss; red for the last 10
$execute store result score #s run.tmp run scoreboard players get $(of)
execute if score #s run.tmp matches ..-1 run scoreboard players set #s run.tmp 0
data modify storage run:data left set value {color: "white"}
execute if score #s run.tmp matches ..10 run data modify storage run:data left.color set value "red"
$data modify storage run:data left.id set value "$(id)"
scoreboard players operation #m run.tmp = #s run.tmp
execute store result storage run:data left.m int 1 run scoreboard players operation #m run.tmp /= #60 run.tmp
scoreboard players operation #s run.tmp %= #60 run.tmp
scoreboard players operation #x run.tmp = #s run.tmp
execute store result storage run:data left.s1 int 1 run scoreboard players operation #x run.tmp /= #10 run.tmp
execute store result storage run:data left.s2 int 1 run scoreboard players operation #s run.tmp %= #10 run.tmp
function run:hud/left_value with storage run:data left
