# As a player who died during the run
scoreboard players set @s run.died 0
scoreboard players add @s run.deaths 1
scoreboard players add #all run.deaths 1
execute if score #hard run.state matches 1 run advancement grant @s only server:run/first_death
execute if score #hard run.state matches 1 run function run:lose
