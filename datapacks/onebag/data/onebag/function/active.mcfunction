# 1 = the challenge is on: a run of the pack "run" is going (never without that pack). Also while it is
# paused: without the sync everybody would own a copy of all items
execute if score #phase run.state matches 1..2 run return 1
return 0
