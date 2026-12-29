# Back to a world without a border
execute if data storage border:tmp area run function border:search/unload with storage border:tmp area
execute if score #st border.tmp matches 2 in minecraft:overworld run function border:default
execute if score #st border.tmp matches 2 in minecraft:the_nether run function border:default
scoreboard players set #st border.tmp 0
