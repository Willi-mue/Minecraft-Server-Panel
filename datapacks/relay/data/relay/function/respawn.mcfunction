$data modify storage relay:tmp r set value {dim: "$(dimension)"}
$data modify storage relay:tmp r.p set value $(pos)
data modify storage relay:tmp r.x set from storage relay:tmp r.p[0]
data modify storage relay:tmp r.y set from storage relay:tmp r.p[1]
data modify storage relay:tmp r.z set from storage relay:tmp r.p[2]
function relay:respawn_set with storage relay:tmp r
