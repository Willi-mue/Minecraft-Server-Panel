# First block in the line of sight within reach; an enchanting table gets a click target
execute if block ~ ~ ~ minecraft:enchanting_table align xyz positioned ~0.5 ~-0.01 ~0.5 run return run function xpbottle:target
execute unless block ~ ~ ~ #xpbottle:see_through run return 0
scoreboard players remove @s xpbottle.tmp 1
execute if score @s xpbottle.tmp matches 1.. positioned ^ ^ ^0.1 run return run function xpbottle:ray
return 0
