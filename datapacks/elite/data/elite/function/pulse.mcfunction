scoreboard players set #t elite.state 10
# Every new monster rolls once. Not the extra mobs of `events` and `wheel`: those packs remove them again
execute as @e[type=#elite:overworld,tag=!elite.seen,tag=!events.mob,tag=!wheel.temp] at @s run function elite:roll
execute if entity @a[advancements={minecraft:story/enter_the_nether=true}] run scoreboard players set #nether elite.state 1
execute if score #nether elite.state matches 1 as @e[type=#elite:nether,tag=!elite.seen,tag=!wheel.temp] at @s run function elite:roll
scoreboard players set #live1 elite.state 0
scoreboard players set #live2 elite.state 0
scoreboard players set #live3 elite.state 0
scoreboard players set #live4 elite.state 0
scoreboard players set #live5 elite.state 0
execute as @e[type=#elite:all,tag=elite.mob] at @s run function elite:mob/pulse
execute if score #live1 elite.state matches 0 unless score #own1 elite.state matches 0 run function elite:bar/free {s: 1}
execute if score #live2 elite.state matches 0 unless score #own2 elite.state matches 0 run function elite:bar/free {s: 2}
execute if score #live3 elite.state matches 0 unless score #own3 elite.state matches 0 run function elite:bar/free {s: 3}
execute if score #live4 elite.state matches 0 unless score #own4 elite.state matches 0 run function elite:bar/free {s: 4}
execute if score #live5 elite.state matches 0 unless score #own5 elite.state matches 0 run function elite:bar/free {s: 5}
