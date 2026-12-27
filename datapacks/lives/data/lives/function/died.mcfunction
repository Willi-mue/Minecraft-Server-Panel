# As a player who died; several deaths in one tick cost one life each, until none is left
execute if score #lives lives.tmp matches ..0 run return 0
scoreboard players remove #lives lives.tmp 1
scoreboard players set #used lives.tmp 1
tellraw @a[scores={lang.de=0}] [{"text": "☠ ", "color": "red"}, {"selector": "@s", "color": "gold"}, {"text": " died. Lives left: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
tellraw @a[scores={lang.de=1}] [{"text": "☠ ", "color": "red"}, {"selector": "@s", "color": "gold"}, {"text": " ist gestorben. Leben übrig: ", "color": "gray"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
function lives:bar
execute as @a at @s run playsound minecraft:block.bell.use master @s ~ ~ ~ 1 0.6
execute if score #lives lives.tmp matches 1.. run return 0
scoreboard players set #end lives.tmp 1
tag @a remove lives.last
tag @s add lives.last
