execute store result storage events:star s.dx int 1 run random value -16..16
execute store result storage events:star s.dz int 1 run random value -16..16
execute store result storage events:star s.yaw int 1 run random value 0..359
function events:stars/drop_at with storage events:star s
