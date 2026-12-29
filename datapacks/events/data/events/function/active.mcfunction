# Every tick while an event runs: the night's progress in the bossbar (lucky fishing: its own countdown), and the one-second timer
execute store result score #t events.state run time of minecraft:overworld query time
scoreboard players remove #t events.state 13000
execute if score #t events.state matches ..0 run scoreboard players set #t events.state 0
execute if score #t events.state matches 10000.. run scoreboard players set #t events.state 10000
execute unless score #kind events.state matches 5 store result bossbar events:night value run scoreboard players get #t events.state
execute if score #kind events.state matches 6 as @e[type=minecraft:item_display,tag=events.star] at @s run function events:stars/fly
execute if score #kind events.state matches 6 run function server:events/star
scoreboard players remove #sec events.state 1
execute if score #sec events.state matches ..0 run function events:second
