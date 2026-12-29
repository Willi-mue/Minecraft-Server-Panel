$execute if block ~ ~ ~ #cursed:chests align xyz positioned ~0.5 ~0.5 ~0.5 run return run function cursed:curse {place: "$(place)"}
$execute if entity @e[type=minecraft:chest_minecart,distance=..0.9] at @n[type=minecraft:chest_minecart] run return run function cursed:curse {place: "$(place)"}
scoreboard players remove #ray cursed.state 1
$execute if score #ray cursed.state matches 1.. positioned ^ ^ ^0.1 run function cursed:ray {place: "$(place)"}
