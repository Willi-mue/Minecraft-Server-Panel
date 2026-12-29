execute as @a unless score @s lang.left matches 0 run function cursed:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function cursed:lang {de: 1}
execute as @a[scores={english=1..}] run function cursed:lang {de: 0}
