# Run this while everybody is online: attributes of offline players cannot be reached
function wheel:run_stop
execute as @e[tag=wheel.temp] at @s run function wheel:vanish
function run:hud/remove {id: "wheel"}
scoreboard objectives remove wheel.set
scoreboard objectives remove wheel.tmp
scoreboard objectives remove wheel.x
scoreboard objectives remove wheel.z
scoreboard objectives remove wheel.hit
data remove storage wheel:tmp e
data remove storage wheel:tmp now
data remove storage wheel:tmp s
data remove storage wheel:tmp slots
data remove storage wheel:tmp colors
tellraw @s[scores={lang.de=0}] "Wheel of fortune: everything removed. You can switch the pack off now."
tellraw @s[scores={lang.de=1}] "Glücksrad: alles entfernt. Du kannst das Pack jetzt ausschalten."
