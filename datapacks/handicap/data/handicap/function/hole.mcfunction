# As and at a player: a random slot of the inventory (not the hotbar) falls out
execute store result storage handicap:tmp s.a int 1 run random value 9..35
function handicap:hole_drop with storage handicap:tmp s
