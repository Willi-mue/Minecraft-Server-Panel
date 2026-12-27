# As and at a player: the new entities go to safe ground within 10 blocks; no such place = no entity
function wheel:near
execute as @e[tag=wheel.new] run function wheel:scatter_one with storage wheel:tmp s
tag @e[tag=wheel.new] add wheel.fresh
tag @e[tag=wheel.new] remove wheel.new
