# As and at a player: the new entities walk a few blocks from the player, so they end up where one can really walk
# to: in the same tunnel, on the same tower. In the air or in water: safe ground within 10 blocks, else no entity
scoreboard players set #down wheel.tmp 0
scoreboard players set #ok wheel.tmp 0
execute align xyz positioned ~0.5 ~ ~0.5 run function wheel:scatter_from
execute if score #ok wheel.tmp matches 0 run function wheel:near
execute if score #ok wheel.tmp matches 0 as @e[tag=wheel.new] run function wheel:scatter_one with storage wheel:tmp s
tag @e[tag=wheel.new] add wheel.fresh
tag @e[tag=wheel.new] remove wheel.new
