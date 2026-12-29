execute as @a run function run:player
execute if score #count run.tmp matches 1.. if entity @a run function run:countdown
execute if score #keep run.tmp matches 1.. run function run:hud/keep
execute if score #fw run.tmp matches 1.. run function run:fireworks
execute if score #phase run.state matches 1 if entity @a run function run:running
execute unless score #phase run.state matches 1 run scoreboard players set @a run.died 0
execute if score #phase run.state matches 2 run function run:paused
