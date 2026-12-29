# Ordinary night: nothing to end or announce
execute if score #kind events.state matches 0 run return 0
scoreboard players operation #last events.state = #kind events.state
function events:stop
# The blood moon report comes two ticks later, when the report of `nightly` (if installed) is written
execute if score #last events.state matches 1 run schedule function events:summary 2t replace
execute if score #last events.state matches 1 run function server:events/survived
tellraw @a[scores={lang.de=1}] [{text: "☀ ", color: "gold"}, {text: "Die Nacht ist vorbei.", color: "yellow"}]
tellraw @a[scores={lang.de=0}] [{text: "☀ ", color: "gold"}, {text: "The night is over.", color: "yellow"}]
