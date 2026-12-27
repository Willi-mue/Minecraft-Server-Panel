scoreboard players set #phase run.state 3
function run:format
function #run:stop
title @a times 10 100 20
title @a subtitle {nbt: "time", storage: "run:data", color: "white"}
title @a[scores={lang.de=0}] title {text: "Dragon defeated!", color: "light_purple"}
title @a[scores={lang.de=1}] title {text: "Drache besiegt!", color: "light_purple"}
execute as @a at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The run is complete!", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Der Run ist geschafft!", "color": "yellow"}]
function run:summary
