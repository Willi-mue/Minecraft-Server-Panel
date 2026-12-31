scoreboard players set #phase run.state 3
function run:format
# The other packs still have their state here
function #run:win
function #run:stop
scoreboard players operation #dragon run.split = #ticks run.state
data modify storage run:data splits.dragon set from storage run:data time
function run:hud/draw
scoreboard players set #keep run.tmp 600
function run:delta {id: "dragon"}
# Strictly faster, or the first finished run
execute store success score #new run.tmp unless score #dragon run.best <= #dragon run.split
execute if score #new run.tmp matches 1 run function run:record
advancement grant @a only server:run/win
title @a times 10 100 20
title @a subtitle [{nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}]
execute if score #new run.tmp matches 1 run title @a[scores={lang.de=0}] subtitle [{text: "★ New record: ", color: "gold"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}]
execute if score #new run.tmp matches 1 run title @a[scores={lang.de=1}] subtitle [{text: "★ Neuer Rekord: ", color: "gold"}, {nbt: "time", storage: "run:data", interpret: true, color: "white"}, {nbt: "delta", storage: "run:data", interpret: true}]
title @a[scores={lang.de=0}] title {text: "Dragon defeated!", color: "light_purple"}
title @a[scores={lang.de=1}] title {text: "Drache besiegt!", color: "light_purple"}
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The run is complete!", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Der Run ist geschafft!", "color": "yellow"}]
function run:summary
function run:save {won: 1}
scoreboard players set #fw run.tmp 160
