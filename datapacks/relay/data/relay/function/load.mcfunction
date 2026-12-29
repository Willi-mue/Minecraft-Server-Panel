# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
scoreboard objectives add deutsch trigger
scoreboard objectives add english trigger
# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it is not set
scoreboard objectives add run.state dummy
# Tags: relay.in = takes part, relay.new = own items not put away yet, relay.w = watcher, relay.run = runner
# relay.id = place in the order; relay.turn = number of the turn the player ran: a runner whose number is not
# #turn left the server and was replaced, what they carry is an old copy
scoreboard objectives add relay.id dummy
scoreboard objectives add relay.turn dummy
# Game mode to go back to (0 survival, 1 adventure); ticks until the own items are put away
scoreboard objectives add relay.mode dummy
scoreboard objectives add relay.wait dummy
# Setting (kept): #minutes per turn
scoreboard objectives add relay.set dummy
execute unless score #minutes relay.set matches 1.. run scoreboard players set #minutes relay.set 5
# #on 1 = relay is on; #left seconds of this turn; #hand > 0 = handover in progress; #cur = id of the runner
scoreboard objectives add relay.tmp dummy
scoreboard players set #60 relay.tmp 60
scoreboard players add #on relay.tmp 0
scoreboard players add #hand relay.tmp 0
scoreboard players add #turn relay.tmp 0
scoreboard players add #left relay.tmp 0
# Storage relay:bag: body = the runner as of the last tick, safe = last place on solid ground,
# own[] = the players' own belongings, due[] = items still to be handed out
execute unless data storage relay:bag own run data modify storage relay:bag own set value []
execute unless data storage relay:bag due run data modify storage relay:bag due set value []
# From older versions of this pack
bossbar remove relay:turn
