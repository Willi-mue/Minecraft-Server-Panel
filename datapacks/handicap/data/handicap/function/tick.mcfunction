execute as @a unless score @s lang.left matches 0 run function handicap:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function handicap:lang {de: 1}
execute as @a[scores={english=1..}] run function handicap:lang {de: 0}
scoreboard players enable @a handicap
execute as @a[scores={handicap=1..}] run function handicap:show
scoreboard players add #tick hc.tmp 1
execute if score #tick hc.tmp matches 20.. run function handicap:clock
