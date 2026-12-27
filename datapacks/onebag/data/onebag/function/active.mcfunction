# 1 = the challenge is on: no run pack, or a run is going. Also while it is paused: without the sync
# everybody would own a copy of all items
execute if score #phase run.state matches 0.. unless score #phase run.state matches 1..2 run return 0
return 1
