# As and at the runner, every tick
function relay:snap_items {to: "body"}
data modify storage relay:bag body.owner set from storage relay:tmp e.UUID
data modify storage relay:bag body.Health set from storage relay:tmp e.Health
data modify storage relay:bag body.food set from storage relay:tmp e.foodLevel
data modify storage relay:bag body.fx set value []
data modify storage relay:bag body.fx set from storage relay:tmp e.active_effects
data remove storage relay:bag body.respawn
data modify storage relay:bag body.respawn set from storage relay:tmp e.respawn
execute store result score #level relay.tmp run experience query @s levels
execute store result score #points relay.tmp run experience query @s points
data modify storage relay:bag body.at.dim set from storage relay:tmp e.Dimension
data modify storage relay:bag body.at.x set from storage relay:tmp e.Pos[0]
data modify storage relay:bag body.at.y set from storage relay:tmp e.Pos[1]
data modify storage relay:bag body.at.z set from storage relay:tmp e.Pos[2]
data modify storage relay:bag body.at.yaw set from storage relay:tmp e.Rotation[0]
data modify storage relay:bag body.at.pitch set from storage relay:tmp e.Rotation[1]
execute unless data storage relay:tmp e{Health: 0.0f} if data storage relay:tmp e{OnGround: 1b} run data modify storage relay:bag safe set from storage relay:bag body.at
