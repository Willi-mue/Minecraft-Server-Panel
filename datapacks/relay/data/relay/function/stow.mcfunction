# As and at a new watcher: keep the own items, levels and respawn point
execute if data entity @s {Health: 0.0f} run return 0
function relay:snap_items {to: "stow"}
function relay:collect {to: "stow"}
data modify storage relay:bag stow.owner set from entity @s UUID
execute store result storage relay:bag stow.level int 1 run experience query @s levels
execute store result storage relay:bag stow.points int 1 run experience query @s points
data modify storage relay:bag stow.respawn set from storage relay:tmp e.respawn
data modify storage relay:bag own append from storage relay:bag stow
data remove storage relay:bag stow
clear @s
experience set @s 0 levels
experience set @s 0 points
tag @s remove relay.new
