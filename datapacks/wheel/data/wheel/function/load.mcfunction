# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge never starts
scoreboard objectives add run.state dummy
# Setting (kept): #minutes between two spins
scoreboard objectives add wheel.set dummy
execute unless score #minutes wheel.set matches 1.. run scoreboard players set #minutes wheel.set 8
# #left = seconds until the next spin, #spin = tick of the running spin (0 = none), #now = running event
# (0 = none) with #rest seconds left, #last = the event before; players: number in the swap; markers: see fuse
scoreboard objectives add wheel.tmp dummy
# Last place and pause of the players while something listens (see listen)
scoreboard objectives add wheel.x dummy
scoreboard objectives add wheel.z dummy
scoreboard objectives add wheel.hit dummy
scoreboard players set #60 wheel.tmp 60
scoreboard players set #10 wheel.tmp 10
scoreboard players add #spin wheel.tmp 0
scoreboard players add #now wheel.tmp 0
execute unless score #left wheel.tmp matches 0.. run function wheel:rewind
# From older versions of this pack
bossbar remove wheel:en
bossbar remove wheel:de
