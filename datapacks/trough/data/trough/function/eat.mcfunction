# In love as after feeding by hand; the game does the rest. The wait is as long as the one after a birth,
# so animals that cannot reach each other do not eat the trough empty.
data modify entity @s InLove set value 600
scoreboard players operation @s trough.next = #now trough.tmp
scoreboard players add @s trough.next 6000
scoreboard players set #fed trough.tmp 1
execute at @s run particle minecraft:heart ~ ~1 ~ 0.4 0.3 0.4 0 5
execute at @s run playsound minecraft:entity.generic.eat neutral @a ~ ~ ~ 0.7 1
