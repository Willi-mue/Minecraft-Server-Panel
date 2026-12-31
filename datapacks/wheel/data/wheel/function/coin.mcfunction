# As and at a player
execute store result score #c wheel.tmp run random value 1..2
playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.5
execute if score #c wheel.tmp matches 1 run give @s minecraft:emerald 3
execute if score #c wheel.tmp matches 1 run tellraw @s[scores={lang.de=0}] {text: "Heads! Three emeralds.", color: "green"}
execute if score #c wheel.tmp matches 1 run tellraw @s[scores={lang.de=1}] {text: "Kopf! Drei Smaragde.", color: "green"}
execute if score #c wheel.tmp matches 1 run return 1
tellraw @s[scores={lang.de=0}] {text: "Tails. Slap!", color: "red"}
tellraw @s[scores={lang.de=1}] {text: "Zahl. Klatsch!", color: "red"}
playsound minecraft:entity.player.attack.crit master @a ~ ~ ~ 1 0.8
rotate @s ~90 ~
damage @s 4 minecraft:generic
