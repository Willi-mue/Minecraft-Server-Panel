# 1 = the challenge is on: the border is up and the timer of the pack "run" is running
execute if score #st border.tmp matches 2 if score #phase run.state matches 1 run return 1
return 0
