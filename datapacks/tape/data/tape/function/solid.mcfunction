# 1 = this point is inside a block. Slabs, stairs and flat blocks by their shape
# shortcut: everything else counts as a full block, add shapes here if fences or torches get in the way
execute if block ~ ~ ~ #tape:see_through run return 0
execute if block ~ ~ ~ #minecraft:slabs[type=double] run return 1
execute if block ~ ~ ~ #minecraft:slabs run return run function tape:part
execute if block ~ ~ ~ #minecraft:stairs run return run function tape:part
execute if block ~ ~ ~ #tape:flat run return run function tape:part
execute if block ~ ~ ~ minecraft:snow[layers=1] run return run function tape:part
# Above the build height the check itself fails, so this line must not be a plain "return 1"
execute unless block ~ ~ ~ #tape:see_through run return 1
return 0
