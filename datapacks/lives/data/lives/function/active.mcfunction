# 1 = the challenge is on: no run pack, or its timer is running
execute if score #phase run.state matches 0.. unless score #phase run.state matches 1 run return 0
return 1
