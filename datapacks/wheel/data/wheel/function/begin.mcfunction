# First tick of a spin: what the wheel shows (slot 0 wins), and a wheel in front of the players
function wheel:random
scoreboard players operation #win wheel.tmp = #r wheel.tmp
function wheel:random_step
data modify storage wheel:tmp slots set value []
scoreboard players set #n wheel.tmp 12
function wheel:slots
execute as @e[type=minecraft:player, gamemode=!spectator] at @s anchored eyes rotated ~ 0 run function wheel:place
function wheel:wheel/fill
execute as @a at @s run playsound minecraft:block.beacon.activate master @s ~ ~ ~ 0.7 1.8
