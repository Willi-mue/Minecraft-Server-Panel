# Once per second, for players who joined or changed their language
scoreboard players add #p run.tmp 1
execute if score #p run.tmp matches 20.. run scoreboard players set #p run.tmp 0
execute if score #p run.tmp matches 0 run function run:hud/draw
