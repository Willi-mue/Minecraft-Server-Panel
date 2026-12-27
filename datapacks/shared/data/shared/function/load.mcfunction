# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
# Health lost in tenths of a point (1 heart = 20), after armor
scoreboard objectives add shared.dmg minecraft.custom:minecraft.damage_taken
scoreboard objectives add shared.tmp dummy
