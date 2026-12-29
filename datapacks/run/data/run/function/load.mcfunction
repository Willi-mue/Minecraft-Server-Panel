# Language of the chat messages: lang.de 0 = English, 1 = German (default); lang.left = left the
# server since the last hello; shared by all packs
scoreboard objectives add lang.de dummy
scoreboard objectives add lang.left minecraft.custom:minecraft.leave_game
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
# #hold 1 = a new world: everything stands still until an operator starts the first run. Not again after a reset
execute unless score #hold run.state matches 0.. if score #phase run.state matches 0 run scoreboard players set #hold run.state 1
execute unless score #hold run.state matches 0.. run scoreboard players set #hold run.state 0
scoreboard objectives add run.x dummy
scoreboard objectives add run.z dummy
# Hold everybody anew: older versions of this pack kept whole blocks here, now it is 1/100 blocks
scoreboard players reset * run.x
scoreboard objectives add run.died deathCount
scoreboard objectives add run.deaths dummy
# Statistics for the awards; ticks at each goal: this run and the record run
scoreboard objectives add run.kills minecraft.custom:minecraft.mob_kills
scoreboard objectives add run.jumps minecraft.custom:minecraft.jump
scoreboard objectives add run.split dummy
scoreboard objectives add run.best dummy
scoreboard objectives add run.tmp dummy
scoreboard players set #10 run.tmp 10
scoreboard players set #20 run.tmp 20
scoreboard players set #60 run.tmp 60
scoreboard players set #40 run.tmp 40
scoreboard players set #-1 run.tmp -1
# The list at the right edge, one per language (see hud/draw)
scoreboard objectives add run.hud dummy {text: "Dragon run", color: "gold", bold: true}
scoreboard objectives add run.hud.de dummy {text: "Drachen-Run", color: "gold", bold: true}
# From older versions of this pack
bossbar remove run:en
bossbar remove run:de
# A restart forgets the freeze. Not while the countdown is running
execute if score #hold run.state matches 1 unless score #count run.tmp matches 1.. run function run:hold/freeze
