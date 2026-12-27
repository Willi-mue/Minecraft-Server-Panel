# As and at a player: an anvil from up to 14 blocks above. CancelDrop: it breaks on landing, places nothing
scoreboard players set #h wheel.tmp 0
execute align xz positioned ~0.5 ~2 ~0.5 run function wheel:anvil_up
