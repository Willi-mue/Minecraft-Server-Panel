# Wider than a block: in a narrow tunnel they would suffocate, so they get small enough there
execute unless block ~-1 ~ ~-1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~-1 ~ ~ #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~-1 ~ ~1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~ ~ ~-1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~ ~ ~1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~1 ~ ~-1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~1 ~ ~ #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~1 ~ ~1 #wheel:free run return run attribute @s minecraft:scale base set 0.6
execute unless block ~ ~2 ~ #wheel:free run attribute @s minecraft:scale base set 0.6
