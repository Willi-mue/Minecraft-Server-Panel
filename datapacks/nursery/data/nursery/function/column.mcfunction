# The ground in this column, up to 3 blocks higher or lower
execute positioned ~ ~0 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~1 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~-1 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~2 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~-2 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~3 ~ if function nursery:free run return run function nursery:spot
execute positioned ~ ~-3 ~ if function nursery:free run return run function nursery:spot
return fail
