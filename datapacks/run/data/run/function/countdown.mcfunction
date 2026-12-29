# Every tick of the countdown while somebody is online
execute if score #count run.tmp matches 100 run title @a times 0 20 5
execute if score #count run.tmp matches 100 run title @a subtitle ""
execute if score #count run.tmp matches 100 run title @a actionbar ""
execute if score #count run.tmp matches 100 run title @a title {text: "5", color: "dark_red", bold: true}
execute if score #count run.tmp matches 80 run title @a title {text: "4", color: "dark_red", bold: true}
execute if score #count run.tmp matches 60 run title @a title {text: "3", color: "red", bold: true}
execute if score #count run.tmp matches 40 run title @a title {text: "2", color: "gold", bold: true}
execute if score #count run.tmp matches 20 run title @a title {text: "1", color: "yellow", bold: true}
scoreboard players operation #r run.tmp = #count run.tmp
scoreboard players operation #r run.tmp %= #20 run.tmp
execute if score #r run.tmp matches 0 as @a at @s run playsound minecraft:block.note_block.pling master @s ~ ~ ~ 1 1
scoreboard players remove #count run.tmp 1
execute if score #count run.tmp matches 0 run function run:go
