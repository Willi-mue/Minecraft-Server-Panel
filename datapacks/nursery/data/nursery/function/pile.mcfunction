# As a pile of saplings: plant where it lies, else try four places nearby
scoreboard players set #four nursery.tmp 0
execute if items entity @s contents #nursery:four run scoreboard players set #four nursery.tmp 1
execute store result score #count nursery.tmp run data get entity @s Item.count
execute if score #four nursery.tmp matches 1 if score #count nursery.tmp matches ..3 run return run function nursery:gather
execute align xyz positioned ~0.5 ~ ~0.5 if function nursery:column run return 1
execute align xyz positioned ~0.5 ~ ~0.5 if function nursery:nearby run return 1
execute align xyz positioned ~0.5 ~ ~0.5 if function nursery:nearby run return 1
execute align xyz positioned ~0.5 ~ ~0.5 if function nursery:nearby run return 1
execute align xyz positioned ~0.5 ~ ~0.5 if function nursery:nearby run return 1
