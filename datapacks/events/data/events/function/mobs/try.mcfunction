# Only on open ground: two air blocks above solid ground, 8 to 24 blocks from the players, and dark (no lit bases)
$execute positioned ~$(dx) ~ ~$(dz) if block ~ ~ ~ air if block ~ ~1 ~ air unless block ~ ~-1 ~ air unless block ~ ~-1 ~ water unless entity @a[distance=..8] if predicate events:dark run function events:mobs/summon
