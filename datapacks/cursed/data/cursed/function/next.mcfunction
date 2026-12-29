# One mob: find a place, summon it there, then the next one
summon minecraft:marker ~ ~ ~ {Tags: ["cursed.walk"]}
scoreboard players set #try cursed.state 12
execute as @n[type=minecraft:marker,tag=cursed.walk] run function cursed:spot/find
$execute at @n[type=minecraft:marker,tag=cursed.walk] run function cursed:mob/$(place)
kill @e[type=minecraft:marker,tag=cursed.walk]
execute as @e[tag=cursed.new] at @s run function cursed:arrive
scoreboard players remove #left cursed.state 1
execute if score #left cursed.state matches 1.. run function cursed:next with entity @s data
