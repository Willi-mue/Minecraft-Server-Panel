# The last life is gone. The run pack ends the run as the player who died last
scoreboard players set #end lives.tmp 0
tellraw @a[scores={lang.de=0}] [{"text": "❤ ", "color": "red"}, {"text": "That was the last life!", "color": "red"}]
tellraw @a[scores={lang.de=1}] [{"text": "❤ ", "color": "red"}, {"text": "Das war das letzte Leben!", "color": "red"}]
# That player may have left in this very tick
execute unless entity @a[tag=lives.last] run tag @r add lives.last
execute as @a[tag=lives.last, limit=1] run function #lives:over
tag @a remove lives.last
execute if score #phase run.state matches 3 run return 0
# No run pack
title @a times 10 100 20
title @a[scores={lang.de=0}] title {text: "Game over", color: "red"}
title @a[scores={lang.de=1}] title {text: "Alles verloren", color: "red"}
execute as @a at @s run playsound minecraft:entity.wither.death master @s ~ ~ ~ 1 1
tellraw @a[scores={lang.de=0}] ["", {"text": "Operators can start again: ", "color": "gray"}, {"text": "[New lives]", "color": "green", "click_event": {"action": "run_command", "command": "function lives:restart"}, "hover_event": {"action": "show_text", "value": "/function lives:restart"}}]
tellraw @a[scores={lang.de=1}] ["", {"text": "Operatoren können neu starten: ", "color": "gray"}, {"text": "[Neue Leben]", "color": "green", "click_event": {"action": "run_command", "command": "function lives:restart"}, "hover_event": {"action": "show_text", "value": "/function lives:restart"}}]
