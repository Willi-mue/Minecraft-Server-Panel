# The wheel has stopped
function wheel:wheel/winner
execute at @e[tag=wheel.big] run particle minecraft:firework ~ ~ ~ 0.7 0.7 0.7 0.1 70
execute at @e[tag=wheel.small] run particle minecraft:firework ~ ~ ~ 0.2 0.2 0.2 0.02 8
execute as @a at @s run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1
execute as @a at @s run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.26
execute as @a at @s run playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.498
