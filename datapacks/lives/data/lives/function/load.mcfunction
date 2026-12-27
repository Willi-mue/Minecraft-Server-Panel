# Language of the chat messages: lang.de 0 = English (default), 1 = German; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
# /trigger lives (or leben) shows the lives and tasks
scoreboard objectives add lives trigger
scoreboard objectives add leben trigger
scoreboard objectives add lives.died deathCount
scoreboard objectives add lives.task dummy
# Settings (kept): #start lives at the start, #max most lives, #gain 0 = tasks earn nothing, 1, 2 = double
scoreboard objectives add lives.set dummy
execute unless score #start lives.set matches 1.. run scoreboard players set #start lives.set 10
execute unless score #max lives.set matches 1.. run scoreboard players set #max lives.set 20
execute unless score #gain lives.set matches 0.. run scoreboard players set #gain lives.set 1
# #lives left, #used 1 = something was lost or earned, #end 1 = the last life went this tick
scoreboard objectives add lives.tmp dummy
bossbar add lives:left {text: "❤", color: "red"}
execute unless score #lives lives.tmp matches 0.. run function lives:run_start
