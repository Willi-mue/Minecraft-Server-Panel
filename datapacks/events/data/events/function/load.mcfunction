# Language of the chat messages: lang.de 0 = English, 1 = German (default); shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# Event state: #kind (0 none, 1 blood moon, 2 fog, 3 double XP, 4 golden harvest,
# 5 lucky fishing, 6 shooting stars), timers, counters.
# Kept across reloads and restarts; #on = 0 switches the random events off (admin)
scoreboard objectives add events.state dummy
execute unless score #on events.state matches 0..1 run scoreboard players set #on events.state 1
# An unset score matches nothing: without this the first night would count as a running event
execute unless score #kind events.state matches 0..6 run scoreboard players set #kind events.state 0
execute unless score #kind events.state matches 1 run function events:sky/clear
