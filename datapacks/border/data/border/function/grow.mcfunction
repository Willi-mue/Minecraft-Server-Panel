# 16 blocks more; operators can run it too when the team is stuck
execute unless score #st border.tmp matches 2 run return 0
scoreboard players add #size border.tmp 16
function border:resize
function border:bar
