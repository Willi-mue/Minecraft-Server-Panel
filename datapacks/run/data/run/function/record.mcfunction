# This run's times become the record (a goal that was skipped has none)
scoreboard players reset * run.best
execute if score #iron run.split matches 1.. run scoreboard players operation #iron run.best = #iron run.split
execute if score #nether run.split matches 1.. run scoreboard players operation #nether run.best = #nether run.split
execute if score #fortress run.split matches 1.. run scoreboard players operation #fortress run.best = #fortress run.split
execute if score #blaze run.split matches 1.. run scoreboard players operation #blaze run.best = #blaze run.split
execute if score #stronghold run.split matches 1.. run scoreboard players operation #stronghold run.best = #stronghold run.split
execute if score #end run.split matches 1.. run scoreboard players operation #end run.best = #end run.split
scoreboard players operation #dragon run.best = #dragon run.split
advancement grant @a only server:run/record
