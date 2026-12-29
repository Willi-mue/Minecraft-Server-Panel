# #x #z = the centre: 16 blocks here and in the Nether (centre / 8, where portals lead)
scoreboard players set #st border.tmp 2
scoreboard players operation #nx border.tmp = #x border.tmp
scoreboard players operation #nx border.tmp /= #8 border.tmp
scoreboard players operation #nz border.tmp = #z border.tmp
scoreboard players operation #nz border.tmp /= #8 border.tmp
execute store result storage border:tmp pos.x int 1 run scoreboard players get #x border.tmp
execute store result storage border:tmp pos.z int 1 run scoreboard players get #z border.tmp
execute store result storage border:tmp pos.nx int 1 run scoreboard players get #nx border.tmp
execute store result storage border:tmp pos.nz int 1 run scoreboard players get #nz border.tmp
# Hardly any trees, water everywhere or chunks that never came: an island with trees, once the place is loaded
scoreboard players set #island border.tmp 0
execute if score #best border.tmp matches ..11 run scoreboard players set #island border.tmp 1
function border:center with storage border:tmp pos
function border:resize
execute as @a run function border:home with storage border:tmp pos
execute if data storage border:tmp area run function border:search/unload with storage border:tmp area
# What a player already has does not count
scoreboard players add #run border.tmp 1
function border:reset
execute as @a run function border:baseline
scoreboard players set #open border.tmp 0
function border:open
scoreboard players set #ticks run.state 0
tellraw @a[scores={lang.de=0}] [{text: "⬜ ", color: "aqua"}, {text: "16 blocks, and 16 more with every new advancement. A stronghold is close, below you. Still to get: ", color: "gray"}, {score: {name: "#open", objective: "border.tmp"}, color: "white"}, {text: " of ", color: "gray"}, {score: {name: "#total", objective: "border.tmp"}, color: "white"}]
tellraw @a[scores={lang.de=1}] [{text: "⬜ ", color: "aqua"}, {text: "16 Blöcke, und 16 mehr mit jedem neuen Fortschritt. Eine Festung liegt in der Nähe unter euch. Noch zu holen: ", color: "gray"}, {score: {name: "#open", objective: "border.tmp"}, color: "white"}, {text: " von ", color: "gray"}, {score: {name: "#total", objective: "border.tmp"}, color: "white"}]
execute as @a at @s run playsound minecraft:block.beacon.activate master @s ~ ~ ~ 1 1.2
function border:bar
function server:border/started
