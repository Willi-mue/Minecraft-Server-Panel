# Ends the relay: from the pack "run", or by an operator with /function relay:stop
execute if score #on relay.tmp matches 0 run return 0
scoreboard players set #on relay.tmp 0
function run:hud/remove {id: "relay"}
# Loose items still on their way to the runner belong to the last runner now
execute if data storage relay:bag due[{run: 1b}] run data modify storage relay:bag due[{run: 1b}].owner set from storage relay:bag body.owner
data remove storage relay:bag due[].run
# The last runner is not here: their copy is void, the relay's items wait for them in the queue
execute if score #cur relay.tmp matches 1.. unless entity @a[tag=relay.run] run function relay:stop_gone
scoreboard players set #hand relay.tmp 0
tellraw @a[scores={lang.de=0}] [{"text": "➜ ", "color": "gold"}, {"text": "The relay is over. Everybody gets their own items back; the last runner keeps the relay's.", "color": "yellow"}]
tellraw @a[scores={lang.de=1}] [{"text": "➜ ", "color": "gold"}, {"text": "Der Staffellauf ist vorbei. Alle bekommen ihre eigenen Items zurück, der letzte Läufer behält die der Staffel.", "color": "yellow"}]
execute as @a[tag=relay.in] at @s run function relay:release
