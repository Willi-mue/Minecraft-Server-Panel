scoreboard players add #tick ping.tmp 1
execute if score #tick ping.tmp matches ..19 run return 0
scoreboard players set #tick ping.tmp 0
execute as @a if score @s ping.ms matches 0.. run function ping:show
