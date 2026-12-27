# As the player who ran /trigger run (1 = menu)
scoreboard players operation #b run.tmp = @s run
scoreboard players set @s run 0
execute if score #b run.tmp matches 2 unless score #phase run.state matches 1..2 run return run function run:start
execute if score #b run.tmp matches 3 if score #phase run.state matches 1 run return run function run:pause
execute if score #b run.tmp matches 4 if score #phase run.state matches 2 run return run function run:resume
execute if score #b run.tmp matches 5 if score #phase run.state matches 2..3 run return run function run:reset
execute if score #b run.tmp matches 6 unless score #phase run.state matches 1..2 run function run:toggle_hard
function run:menu
