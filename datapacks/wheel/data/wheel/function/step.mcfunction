# The next block: level, one up or one down. Fails if one cannot stand there
execute if block ~ ~ ~ #wheel:free if block ~ ~1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:bad_ground run return run function wheel:walk
execute positioned ~ ~1 ~ if block ~ ~ ~ #wheel:free if block ~ ~1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:bad_ground run return run function wheel:walk
execute if block ~ ~1 ~ #wheel:free positioned ~ ~-1 ~ if block ~ ~ ~ #wheel:free if block ~ ~1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:free unless block ~ ~-1 ~ #wheel:bad_ground run return run function wheel:walk
return fail
