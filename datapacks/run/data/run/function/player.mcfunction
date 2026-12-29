# Every tick as every player: language and /trigger run
execute unless score @s lang.left matches 0 run function run:hello
scoreboard players enable @s deutsch
scoreboard players enable @s english
execute if score @s deutsch matches 1.. run function run:lang {de: 1}
execute if score @s english matches 1.. run function run:lang {de: 0}
scoreboard players enable @s run
execute if score @s run matches 1.. run function run:button
