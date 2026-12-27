# Run this while everybody is online: attributes of offline players cannot be reached
function wheel:run_stop
execute as @e[tag=wheel.temp] at @s run function wheel:vanish
bossbar remove wheel:en
bossbar remove wheel:de
scoreboard objectives remove wheel.set
scoreboard objectives remove wheel.tmp
data remove storage wheel:tmp e
data remove storage wheel:tmp now
data remove storage wheel:tmp s
tellraw @s "Wheel of fortune: everything removed. You can switch the pack off now."
