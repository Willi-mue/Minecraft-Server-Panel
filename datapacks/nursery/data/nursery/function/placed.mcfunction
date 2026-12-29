# As the player who just placed a Baumschule (a jukebox that keeps the item's custom_data). The trigger does
# not tell where, so look at every block within reach, once.
advancement revoke @s only nursery:placed
execute align xyz positioned ~0.5 ~-6 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~-5 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~-4 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~-3 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~-2 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~-1 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~0 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~1 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~2 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~3 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~4 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~5 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~6 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~7 ~0.5 run function nursery:find_x
execute align xyz positioned ~0.5 ~8 ~0.5 run function nursery:find_x
