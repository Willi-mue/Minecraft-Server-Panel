# The running event is over: its mobs vanish, attributes go back
execute if score #now wheel.tmp matches 0 run return 0
function wheel:finish_of with storage wheel:tmp now
scoreboard players set #now wheel.tmp 0
execute as @e[tag=wheel.temp] at @s run function wheel:vanish
execute as @a run function wheel:attributes
function wheel:bar_name
