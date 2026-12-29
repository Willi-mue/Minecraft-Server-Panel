# For operators: end the wait at the start of a new world without a run
execute unless score #hold run.state matches 1 run return 0
execute if score #count run.tmp matches 1.. run return 0
function run:hold/end
function run:hold/unfreeze
tellraw @a[scores={lang.de=0}] [{"text": "⚔ ", "color": "gold"}, {"text": "The world is moving. /trigger run starts a run.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "⚔ ", "color": "gold"}, {"text": "Die Welt läuft. /trigger run startet einen Run.", "color": "yellow"}]
