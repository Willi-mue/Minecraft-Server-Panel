# As the marker where the player stood. Bonus loot first, then 3-5 mobs
execute as @n[type=minecraft:marker,tag=cursed.chest,distance=..12] at @s run function cursed:bonus
# On a slab, stair or path the free space begins one block higher
execute unless block ~ ~ ~ #cursed:swim run tp @s ~ ~1 ~
# In water only drowned make sense, and only they may be placed in it
scoreboard players set #wet cursed.state 0
execute at @s if block ~ ~ ~ #cursed:swim unless block ~ ~ ~ #cursed:free run data modify entity @s data.place set value "sea"
execute if data entity @s data{place: "sea"} run scoreboard players set #wet cursed.state 1
execute store result score #left cursed.state run random value 3..5
execute at @s run function server:cursed/wave
execute at @s run function cursed:next with entity @s data
kill @s
