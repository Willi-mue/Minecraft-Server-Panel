# Every tick. One chunk per 10 ticks, nearest to the stronghold first: forceload waits until the chunk is
# generated, so many at once would freeze the server. At most 4 x 25 places = about 50 s
scoreboard players set #ticks run.state 0
scoreboard players add #wait border.tmp 1
execute unless score #wait border.tmp matches 10.. run return 0
scoreboard players set #wait border.tmp 0
execute if data storage border:tmp area run function border:search/try with storage border:tmp area
execute unless score #st border.tmp matches 1 run return 0
execute if data storage border:tmp area run function border:search/unload with storage border:tmp area
execute unless data storage border:tmp todo[0] run return run function border:search/next
execute store result score #cx border.tmp run data get storage border:tmp todo[0].x
execute store result score #cz border.tmp run data get storage border:tmp todo[0].z
data remove storage border:tmp todo[0]
execute store result storage border:tmp area.x int 1 run scoreboard players operation #cx border.tmp += #sx border.tmp
execute store result storage border:tmp area.z int 1 run scoreboard players operation #cz border.tmp += #sz border.tmp
function border:search/load with storage border:tmp area
