# As the player whose death ended the run
scoreboard players set #phase run.state 3
function run:format
function #run:stop
function run:hud/draw
scoreboard players set #keep run.tmp 600
title @a times 10 100 20
title @a subtitle {nbt: "time", storage: "run:data", interpret: true, color: "white"}
title @a[scores={lang.de=0}] title {text: "Run failed", color: "red"}
title @a[scores={lang.de=1}] title {text: "Run gescheitert", color: "red"}
execute as @a at @s run playsound minecraft:entity.wither.death master @s ~ ~ ~ 1 1
tellraw @a[scores={lang.de=0}] [{"text": "☠ ", "color": "gold"}, {"selector": "@s", "color": "gold"}, {"text": " died. The run is over!", "color": "red"}]
tellraw @a[scores={lang.de=1}] [{"text": "☠ ", "color": "gold"}, {"selector": "@s", "color": "gold"}, {"text": " ist gestorben. Der Run ist vorbei!", "color": "red"}]
function run:summary
function run:save {won: 0}
