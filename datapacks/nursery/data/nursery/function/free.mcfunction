# Air on earth, and room for a tree above
execute unless block ~ ~ ~ #minecraft:air run return fail
execute unless block ~ ~-1 ~ #minecraft:substrate_overworld run return fail
execute unless block ~ ~1 ~ #nursery:open run return fail
execute unless block ~ ~2 ~ #nursery:open run return fail
execute unless block ~ ~3 ~ #nursery:open run return fail
execute unless block ~ ~4 ~ #nursery:open run return fail
execute unless block ~ ~5 ~ #nursery:open run return fail
execute unless block ~ ~6 ~ #nursery:open run return fail
return 1
