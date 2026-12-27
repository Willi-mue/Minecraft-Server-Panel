scoreboard players add @a lang.de 0
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function run:lang {de: 1}
execute as @a[scores={english=1..}] run function run:lang {de: 0}
scoreboard players enable @a run
execute as @a[scores={run=1..}] run function run:button
execute if score #phase run.state matches 1 if entity @a run function run:running
execute unless score #phase run.state matches 1 run scoreboard players set @a run.died 0
execute if score #phase run.state matches 2 run function run:paused
