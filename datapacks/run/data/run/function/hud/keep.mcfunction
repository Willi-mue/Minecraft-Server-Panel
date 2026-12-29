# The list of a finished run stays for a while
scoreboard players remove #keep run.tmp 1
execute if score #keep run.tmp matches 0 run function run:hud/off
