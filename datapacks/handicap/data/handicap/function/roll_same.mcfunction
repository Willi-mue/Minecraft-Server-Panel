# The first player's roll counts for all; who already has it keeps it
execute as @r[gamemode=!spectator] run function handicap:roll_one
scoreboard players set #fresh hc.tmp 0
execute as @a[gamemode=!spectator] run function handicap:pick
