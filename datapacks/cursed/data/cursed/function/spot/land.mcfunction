# At most 4 blocks down, else stay where we were (a pit); in water no floor is needed
execute if block ~ ~ ~ #cursed:swim unless block ~ ~ ~ #cursed:free run return run tp @s ~ ~ ~
execute unless block ~ ~-1 ~ #cursed:free run return run tp @s ~ ~ ~
execute unless block ~ ~-2 ~ #cursed:free run return run tp @s ~ ~-1 ~
execute unless block ~ ~-3 ~ #cursed:free run return run tp @s ~ ~-2 ~
execute unless block ~ ~-4 ~ #cursed:free run return run tp @s ~ ~-3 ~
execute unless block ~ ~-5 ~ #cursed:free run return run tp @s ~ ~-4 ~
