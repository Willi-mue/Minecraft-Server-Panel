# Back to "ready"
function run:clear
scoreboard players set #phase run.state 0
function #run:stop
function run:hud/off
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The run was reset. /trigger run starts a new one.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Der Run wurde zurückgesetzt. /trigger run startet einen neuen.", "color": "yellow"}]
