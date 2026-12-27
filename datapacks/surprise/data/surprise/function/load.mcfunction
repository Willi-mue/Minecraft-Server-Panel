# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
# #seconds between two items (change: /scoreboard players set #seconds surprise.tmp 30), #left until the next
scoreboard objectives add surprise.tmp dummy
execute unless score #seconds surprise.tmp matches 1.. run scoreboard players set #seconds surprise.tmp 60
execute unless score #left surprise.tmp matches 1.. run function surprise:run_start
