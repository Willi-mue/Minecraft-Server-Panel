# As and at the first player
function relay:snap
data modify storage relay:bag body.inv set value []
data modify storage relay:bag body.x set value []
data remove storage relay:bag body.eq
scoreboard players set #level relay.tmp 0
scoreboard players set #points relay.tmp 0
data modify storage relay:bag safe set from storage relay:bag body.at
# No bed: the relay respawns where it started (a data pack cannot take away a respawn point again)
execute if data storage relay:bag body.respawn run return 0
data modify storage relay:bag body.respawn set value {pos: [I; 0, 0, 0]}
data modify storage relay:bag body.respawn.dimension set from storage relay:bag body.at.dim
execute store result storage relay:bag body.respawn.pos[0] int 1 run data get entity @s Pos[0]
execute store result storage relay:bag body.respawn.pos[1] int 1 run data get entity @s Pos[1]
execute store result storage relay:bag body.respawn.pos[2] int 1 run data get entity @s Pos[2]
