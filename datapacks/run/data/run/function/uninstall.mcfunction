execute if score #hold run.state matches 1 run function run:hold/unfreeze
function run:hold/end
function #run:stop
function run:hud/off
scoreboard objectives remove run
scoreboard objectives remove run.died
scoreboard objectives remove run.x
scoreboard objectives remove run.z
scoreboard objectives remove run.deaths
scoreboard objectives remove run.tmp
scoreboard objectives remove run.kills
scoreboard objectives remove run.jumps
scoreboard objectives remove run.split
# run.best (the record) and the list of runs (run:data runs) stay
scoreboard objectives remove run.hud
scoreboard objectives remove run.hud.de
# The other challenge packs read #phase: not set = off
scoreboard players reset * run.state
data remove storage run:hold x
data remove storage run:hold z
data remove storage run:data t
data remove storage run:data time
data remove storage run:data splits
data remove storage run:data dragon
data remove storage run:data delta
data remove storage run:data diff
data remove storage run:data next
data remove storage run:data target
data remove storage run:data record
data remove storage run:data left
data remove storage run:data run
tellraw @s[scores={lang.de=0}] "Dragon run: timer removed, the record is kept. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Drachen-Run: Timer entfernt, der Rekord bleibt. Du kannst das Pack jetzt ausschalten."
