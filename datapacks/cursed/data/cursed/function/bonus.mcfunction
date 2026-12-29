# As the chest marker, at it. Chest broken in the meantime: the loot lies there
scoreboard players set #ok cursed.state 0
execute store success score #ok cursed.state if block ~ ~ ~ #cursed:chests run loot insert ~ ~ ~ loot cursed:bonus
execute if score #ok cursed.state matches 0 as @n[type=minecraft:chest_minecart,distance=..3] run function cursed:cart/start
execute if score #ok cursed.state matches 0 run loot spawn ~ ~0.5 ~ loot cursed:bonus
kill @s
