# Language of the chat messages: lang.de 0 = English (default), 1 = German; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# /trigger run = menu, set 2..6 = the menu's buttons
scoreboard objectives add run trigger
# #phase 0 ready, 1 running, 2 paused, 3 over (read by the other challenge packs); #hard 1 = the first
# death ends the run; #ticks = time; shortcut: counts game ticks, so a lagging server slows the timer,
# use /stopwatch if real time matters
scoreboard objectives add run.state dummy
execute unless score #phase run.state matches 0.. run scoreboard players set #phase run.state 0
execute unless score #hard run.state matches 0.. run scoreboard players set #hard run.state 0
execute unless score #ticks run.state matches 0.. run scoreboard players set #ticks run.state 0
scoreboard objectives add run.died deathCount
scoreboard objectives add run.deaths dummy
scoreboard objectives add run.tmp dummy
scoreboard players set #10 run.tmp 10
scoreboard players set #20 run.tmp 20
scoreboard players set #60 run.tmp 60
