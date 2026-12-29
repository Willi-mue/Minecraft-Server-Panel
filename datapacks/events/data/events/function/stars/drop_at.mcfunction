# Starts 44 blocks up the flight path, so its 22 steps of 2 blocks end exactly on the ground (never over lava)
$execute positioned ~$(dx) ~ ~$(dz) positioned over motion_blocking_no_leaves unless block ~ ~-1 ~ minecraft:lava rotated $(yaw) 55 positioned ^ ^ ^-44 summon minecraft:item_display run function events:stars/init_land
