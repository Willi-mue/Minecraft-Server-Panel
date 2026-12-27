# Two random slots of hotbar + inventory
execute store result storage handicap:tmp s.a int 1 run random value 0..35
execute store result storage handicap:tmp s.b int 1 run random value 0..35
function handicap:swap with storage handicap:tmp s
