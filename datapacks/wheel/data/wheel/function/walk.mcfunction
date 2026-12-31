# As a new entity, at the place it has reached: mostly straight on, another direction after a wall
execute if score #steps wheel.tmp matches ..0 run return run function wheel:put
scoreboard players remove #steps wheel.tmp 1
execute store result score #c wheel.tmp run random value 1..4
execute if score #c wheel.tmp matches 1 store result score #dir wheel.tmp run random value 1..4
scoreboard players operation #c wheel.tmp = #dir wheel.tmp
execute if score #c wheel.tmp matches 1 positioned ~1 ~ ~ if function wheel:step run return 1
execute if score #c wheel.tmp matches 2 positioned ~-1 ~ ~ if function wheel:step run return 1
execute if score #c wheel.tmp matches 3 positioned ~ ~ ~1 if function wheel:step run return 1
execute if score #c wheel.tmp matches 4 positioned ~ ~ ~-1 if function wheel:step run return 1
execute store result score #dir wheel.tmp run random value 1..4
return run function wheel:walk
