# 64 samples of the 16x16 blocks: a tree covers about 6 of them
scoreboard players set #trees border.tmp 0
scoreboard players set #water border.tmp 0
function border:search/count
execute if score #water border.tmp matches 17.. run return 0
execute if score #trees border.tmp <= #best border.tmp run return 0
scoreboard players operation #best border.tmp = #trees border.tmp
scoreboard players operation #x border.tmp = #cx border.tmp
scoreboard players operation #z border.tmp = #cz border.tmp
execute if score #trees border.tmp matches 12.. run function border:search/found
