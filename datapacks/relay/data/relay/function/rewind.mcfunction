# A full turn from now on
scoreboard players operation #left relay.tmp = #minutes relay.set
scoreboard players operation #left relay.tmp *= #60 relay.tmp
execute store result bossbar relay:turn max run scoreboard players get #left relay.tmp
execute store result bossbar relay:turn value run scoreboard players get #left relay.tmp
