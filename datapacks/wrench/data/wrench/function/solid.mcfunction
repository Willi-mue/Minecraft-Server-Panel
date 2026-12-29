# 1 = this point is inside a block. Slabs and stairs by their shape, everything else as a full block
execute if block ~ ~ ~ #wrench:see_through run return 0
execute if block ~ ~ ~ #minecraft:slabs[type=double] run return 1
execute if block ~ ~ ~ #minecraft:slabs run return run function wrench:part
execute if block ~ ~ ~ #minecraft:stairs run return run function wrench:part
return 1
