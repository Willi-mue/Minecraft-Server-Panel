# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge never starts
scoreboard objectives add run.state dummy
function handicap:objectives
scoreboard objectives add hc.sprint dummy
# Seconds without sky, seconds in the same block (hc.x, hc.z), jumps since the last pain
scoreboard objectives add hc.cave dummy
scoreboard objectives add hc.still dummy
scoreboard objectives add hc.x dummy
scoreboard objectives add hc.z dummy
scoreboard objectives add hc.jumps minecraft.custom:minecraft.jump
# /trigger handicap shows the player's own handicaps
scoreboard objectives add handicap trigger
# Settings (kept): #minutes between two rolls, #max per player, #sync 1 = everybody gets the same
scoreboard objectives add hc.set dummy
execute unless score #minutes hc.set matches 1.. run scoreboard players set #minutes hc.set 5
# One at a time is the default. Worlds from before that still have the old default 3: changed once
execute unless score #v hc.set matches 1 run scoreboard players set #max hc.set 1
scoreboard players set #v hc.set 1
execute unless score #sync hc.set matches 0.. run scoreboard players set #sync hc.set 0
# Scratch; #left = seconds until the next roll, #seq = running number of given handicaps
scoreboard objectives add hc.tmp dummy
scoreboard players set #60 hc.tmp 60
scoreboard players set #1 hc.tmp 1
scoreboard players set #2 hc.tmp 2
scoreboard players set #-1 hc.tmp -1
execute unless score #left hc.tmp matches 0.. run function handicap:rewind
# From older versions of this pack
bossbar remove handicap:next
