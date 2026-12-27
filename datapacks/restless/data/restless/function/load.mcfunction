# #phase run.state belongs to the pack "run" (0 ready, 1 running, 2 paused, 3 over); without that pack it
# is not set and the challenge is always on
scoreboard objectives add run.state dummy
# Block position a second ago, seconds without moving on, scratch
scoreboard objectives add restless.x dummy
scoreboard objectives add restless.y dummy
scoreboard objectives add restless.z dummy
scoreboard objectives add restless.s dummy
scoreboard objectives add restless.tmp dummy
