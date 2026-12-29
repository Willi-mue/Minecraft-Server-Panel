# One ring after the other around the clicked block, so a short supply builds the nearest ones
tag @e[type=minecraft:marker, tag=wand.now] remove wand.now
tag @e[type=minecraft:marker, tag=wand.next] add wand.now
tag @e[type=minecraft:marker, tag=wand.now] remove wand.next
execute as @e[type=minecraft:marker, tag=wand.now] at @s run function wand:cell with storage wand:tmp row
execute if score #left wand.tmp matches 1.. if entity @e[type=minecraft:marker, tag=wand.next] run function wand:wave
