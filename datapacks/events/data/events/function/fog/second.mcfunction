# Fog night: a dark wave for every player (6 s every 12 s), quiet cave sounds, a few extra mobs
scoreboard players remove #mob events.state 1
execute if score #mob events.state matches ..0 run function events:mobs/spawn_round
scoreboard players remove #dark events.state 1
execute if score #dark events.state matches ..0 run function events:fog/wave
scoreboard players remove #snd events.state 1
execute if score #snd events.state matches ..0 run function events:fog/cave
