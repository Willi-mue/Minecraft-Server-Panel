# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge never starts
scoreboard objectives add run.state dummy
# #st 0 = off, 1 = looking for a start place, 2 = the border is on; #size = its width, #n = advancements
# counted, #run = number of this run, #x #z / #nx #nz = centre in the overworld / Nether
scoreboard objectives add border.tmp dummy
execute unless score #st border.tmp matches 0.. run scoreboard players set #st border.tmp 0
scoreboard players add #run border.tmp 0
scoreboard players set #2 border.tmp 2
scoreboard players set #8 border.tmp 8
scoreboard players set #16 border.tmp 16
# Per advancement: 1 = counted in this run
scoreboard objectives add border.done dummy
# Per player: the run in which their old advancements were noted (tags border.had.*)
scoreboard objectives add border.seen dummy
