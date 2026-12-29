execute as @a unless score @s lang.left matches 0 run function wheel:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function wheel:lang {de: 1}
execute as @a[scores={english=1..}] run function wheel:lang {de: 0}
execute if score #spin wheel.tmp matches 1.. run function wheel:spinning
execute if score #now wheel.tmp matches 1.. as @e[type=minecraft:marker, tag=wheel.fuse] at @s run function wheel:fuse
scoreboard players add #tick wheel.tmp 1
execute if score #tick wheel.tmp matches 20.. run function wheel:clock
