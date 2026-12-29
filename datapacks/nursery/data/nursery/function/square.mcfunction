# The other three places of a 2x2
execute positioned ~1 ~ ~ unless function nursery:free run return fail
execute positioned ~1 ~ ~ if function nursery:trees run return fail
execute positioned ~ ~ ~1 unless function nursery:free run return fail
execute positioned ~ ~ ~1 if function nursery:trees run return fail
execute positioned ~1 ~ ~1 unless function nursery:free run return fail
execute positioned ~1 ~ ~1 if function nursery:trees run return fail
return 1
