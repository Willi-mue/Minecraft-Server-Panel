# Is there a sapling or log within 3 blocks to any side?
execute positioned ~-3 ~ ~ if function nursery:trees_z run return 1
execute positioned ~-2 ~ ~ if function nursery:trees_z run return 1
execute positioned ~-1 ~ ~ if function nursery:trees_z run return 1
execute positioned ~0 ~ ~ if function nursery:trees_z run return 1
execute positioned ~1 ~ ~ if function nursery:trees_z run return 1
execute positioned ~2 ~ ~ if function nursery:trees_z run return 1
execute positioned ~3 ~ ~ if function nursery:trees_z run return 1
return fail
