execute as @a unless score @s lang.left matches 0 run function lives:hello
scoreboard players enable @a deutsch
scoreboard players enable @a english
execute as @a[scores={deutsch=1..}] run function lives:lang {de: 1}
execute as @a[scores={english=1..}] run function lives:lang {de: 0}
scoreboard players enable @a lives
scoreboard players enable @a leben
execute as @a[scores={lives=1..}] run function lives:show
execute as @a[scores={leben=1..}] run function lives:show
# One tick after the last death: by then the run pack has counted it too, whichever pack ticks first
execute if score #end lives.tmp matches 1 run function lives:end
execute if entity @a[scores={lives.died=1..}] run function lives:deaths
scoreboard players add #tick lives.tmp 1
execute if score #tick lives.tmp matches 20.. run function lives:bar
