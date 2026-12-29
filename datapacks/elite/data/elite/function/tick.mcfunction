execute as @a unless score @s lang.left matches 0 run function elite:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function elite:lang {de: 1}
execute as @a[scores={english=1..}] run function elite:lang {de: 0}
# Everything else twice a second
scoreboard players remove #t elite.state 1
execute unless score #t elite.state matches 1.. run function elite:pulse
