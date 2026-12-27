# Language of the chat messages: lang.de 0 = English (default), 1 = German; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
# Setting (kept): #minutes between two spins
scoreboard objectives add wheel.set dummy
execute unless score #minutes wheel.set matches 1.. run scoreboard players set #minutes wheel.set 5
# #left = seconds until the next spin, #spin = tick of the running spin (0 = none), #now = running event
# (0 = none) with #rest seconds left, #last = the event before; players: number in the swap; markers: see fuse
scoreboard objectives add wheel.tmp dummy
scoreboard players set #60 wheel.tmp 60
scoreboard players set #10 wheel.tmp 10
scoreboard players add #spin wheel.tmp 0
scoreboard players add #now wheel.tmp 0
execute unless score #left wheel.tmp matches 0.. run function wheel:rewind
# One bar per language: until the next spin, or the time left of the running event
bossbar add wheel:en "Wheel of fortune"
bossbar add wheel:de "Glücksrad"
function wheel:bar_name
