scoreboard players set #phase run.state 2
function run:hud/draw
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The run is paused: /trigger run", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Der Run ist pausiert: /trigger run", "color": "yellow"}]
