# The colours start #c slices further on
execute if score #c wheel.tmp matches ..0 run return 0
data modify storage wheel:tmp colors append from storage wheel:tmp colors[0]
data remove storage wheel:tmp colors[0]
scoreboard players remove #c wheel.tmp 1
function wheel:turn_colors
