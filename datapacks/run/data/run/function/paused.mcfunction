# Blinks once per second
scoreboard players add #p run.tmp 1
execute if score #p run.tmp matches 20.. run scoreboard players set #p run.tmp 0
execute if score #p run.tmp matches 0 run title @a actionbar [{text: "⏸ ", color: "gray"}, {nbt: "time", storage: "run:data", color: "gray"}]
