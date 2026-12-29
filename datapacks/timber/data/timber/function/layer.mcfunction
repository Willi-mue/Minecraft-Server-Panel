# As a stump: wait until the leaves know that no log is near (distance 7), then one layer per tick from
# below. These are exactly the leaves the game would remove later, with the same drops.
scoreboard players add @s timber.tmp 1
execute if score @s timber.tmp matches ..12 run return 0
execute if score @s timber.tmp matches 13 run return run tp @s ~ ~-5 ~
fill ~-14 ~ ~-14 ~14 ~ ~14 minecraft:air replace #minecraft:leaves[persistent=false, distance=7] destroy
tp @s ~ ~1 ~
execute if score @s timber.tmp matches 65.. run kill @s
