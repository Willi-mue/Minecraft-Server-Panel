# The first player's roll counts for all; who already has it keeps it
execute as @r[gamemode=!spectator] run function handicap:roll_one
execute as @a[gamemode=!spectator] run function handicap:pick
