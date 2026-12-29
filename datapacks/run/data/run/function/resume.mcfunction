scoreboard players set #phase run.state 1
function run:hud/draw
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The run continues!", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Der Run geht weiter!", "color": "yellow"}]
