# Language of the chat messages: lang.de 0 = English (default), 1 = German; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
function handicap:objectives
scoreboard objectives add hc.sprint dummy
# /trigger handicap shows the player's own handicaps
scoreboard objectives add handicap trigger
# Settings (kept): #minutes between two rolls, #max per player, #sync 1 = everybody gets the same
scoreboard objectives add hc.set dummy
execute unless score #minutes hc.set matches 1.. run scoreboard players set #minutes hc.set 10
execute unless score #max hc.set matches 1.. run scoreboard players set #max hc.set 3
execute unless score #sync hc.set matches 0.. run scoreboard players set #sync hc.set 0
# Scratch; #left = seconds until the next roll, #seq = running number of given handicaps
scoreboard objectives add hc.tmp dummy
scoreboard players set #60 hc.tmp 60
execute unless score #left hc.tmp matches 0.. run function handicap:rewind
bossbar add handicap:next {text: "Handicap", color: "red"}
bossbar set handicap:next color red
