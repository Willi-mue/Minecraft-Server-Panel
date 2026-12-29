# 1 = this point is inside a block. Slabs and stairs by their shape, everything else as a full block
execute if block ~ ~ ~ #wand:see_through run return 0
execute if block ~ ~ ~ #minecraft:slabs[type=double] run return 1
execute if block ~ ~ ~ #minecraft:slabs run return run function wand:part
execute if block ~ ~ ~ #minecraft:stairs run return run function wand:part
# Above the build height the check itself fails, so this line must not be a plain "return 1"
execute unless block ~ ~ ~ #wand:see_through run return 1
return 0
