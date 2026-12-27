# Shown while a run is running or paused, and always without the run pack
scoreboard players set #tick lives.tmp 0
execute if score #phase run.state matches 0.. unless score #phase run.state matches 1..2 run return run bossbar set lives:left players
bossbar set lives:left name [{text: "❤ ", color: "red"}, {score: {name: "#lives", objective: "lives.tmp"}, color: "white"}]
# Full = the lives at the start; more than that stays full
execute store result bossbar lives:left max run scoreboard players get #start lives.set
execute store result bossbar lives:left value run scoreboard players get #lives lives.tmp
bossbar set lives:left color green
execute if score #lives lives.tmp matches ..5 run bossbar set lives:left color yellow
execute if score #lives lives.tmp matches ..2 run bossbar set lives:left color red
bossbar set lives:left players @a
