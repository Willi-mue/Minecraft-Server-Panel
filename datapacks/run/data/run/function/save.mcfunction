# The finished run goes into the list of all runs (times in ticks). The panel copies it from there into runs.csv;
# the random id tells it which ones it already has
$data modify storage run:data row set value {won: $(won)b, t: {}}
execute store result storage run:data row.id int 1 run random value 1..2000000000
execute store result storage run:data row.ticks int 1 run scoreboard players get #ticks run.state
execute store result storage run:data row.deaths int 1 run scoreboard players get #all run.deaths
execute if score #iron run.split matches 1.. store result storage run:data row.t.iron int 1 run scoreboard players get #iron run.split
execute if score #nether run.split matches 1.. store result storage run:data row.t.nether int 1 run scoreboard players get #nether run.split
execute if score #fortress run.split matches 1.. store result storage run:data row.t.fortress int 1 run scoreboard players get #fortress run.split
execute if score #blaze run.split matches 1.. store result storage run:data row.t.blaze int 1 run scoreboard players get #blaze run.split
execute if score #stronghold run.split matches 1.. store result storage run:data row.t.stronghold int 1 run scoreboard players get #stronghold run.split
execute if score #end run.split matches 1.. store result storage run:data row.t.end int 1 run scoreboard players get #end run.split
execute if score #dragon run.split matches 1.. store result storage run:data row.t.dragon int 1 run scoreboard players get #dragon run.split
data modify storage run:data runs append from storage run:data row
data remove storage run:data row
