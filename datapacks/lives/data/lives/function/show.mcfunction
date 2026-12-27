# As the player who ran /trigger lives or leben
scoreboard players set @s lives 0
scoreboard players set @s leben 0
tellraw @s[scores={lang.de=0}] [{"text": "❤ ", "color": "red"}, {"text": "Lives left: ", "color": "yellow"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
tellraw @s[scores={lang.de=1}] [{"text": "❤ ", "color": "red"}, {"text": "Leben übrig: ", "color": "yellow"}, {"score": {"name": "#lives", "objective": "lives.tmp"}, "color": "white"}]
execute if score #phase run.state matches 0 run tellraw @s[scores={lang.de=0}] {text: "  Waiting for the run to start: /trigger run", color: "gray"}
execute if score #phase run.state matches 0 run tellraw @s[scores={lang.de=1}] {text: "  Wartet auf den Start des Runs: /trigger run", color: "gray"}
execute if score #gain lives.set matches 0 run return 0
tellraw @s[scores={lang.de=0}] ["", {"text": "Tasks that earn lives (once per run):", "color": "gray"}]
tellraw @s[scores={lang.de=1}] ["", {"text": "Aufgaben, die Leben bringen (einmal pro Run):", "color": "gray"}]
function lives:list
