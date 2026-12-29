# 1 = the challenge is on: the timer of the pack "run" is running (never without that pack)
execute if score #phase run.state matches 1 run return 1
return 0
