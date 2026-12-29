execute as @a unless score @s lang.left matches 0 run function events:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function events:lang {de: 1}
execute as @a[scores={english=1..}] run function events:lang {de: 0}
# Night = overworld clock 13000..22999 (also after sleeping: dawn). One night = one roll at dusk
execute store result score #now events.state if predicate events:night
execute if score #now events.state matches 1 unless score #night events.state matches 1 run function events:dusk
execute if score #now events.state matches 0 if score #night events.state matches 1 run function events:dawn
scoreboard players operation #night events.state = #now events.state
execute unless score #kind events.state matches 0 run function events:active
# A star whose chunk was unloaded in flight would hang in the sky when somebody comes back
execute unless score #kind events.state matches 6 run kill @e[type=minecraft:item_display,tag=events.star]
