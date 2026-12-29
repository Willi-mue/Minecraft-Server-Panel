execute as @a unless score @s lang.left matches 0 run function border:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function border:lang {de: 1}
execute as @a[scores={english=1..}] run function border:lang {de: 0}
execute if score #st border.tmp matches 1 if entity @a run function border:search/step
execute if score #st border.tmp matches 2 run function border:guard with storage border:tmp box
scoreboard players add #tick border.tmp 1
execute if score #tick border.tmp matches 20.. run function border:second
