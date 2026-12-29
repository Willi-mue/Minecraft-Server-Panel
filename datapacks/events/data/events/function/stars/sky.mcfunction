# High above the position, in a random direction
execute store result storage events:star s.dx int 1 run random value -45..45
execute store result storage events:star s.dy int 1 run random value 40..65
execute store result storage events:star s.dz int 1 run random value -45..45
execute store result storage events:star s.yaw int 1 run random value 0..359
function events:stars/sky_at with storage events:star s
