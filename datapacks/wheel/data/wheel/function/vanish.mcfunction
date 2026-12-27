# As and at a summoned entity: gone without a death animation, its loot falls into the void
particle minecraft:poof ~ ~0.5 ~ 0.3 0.3 0.3 0.02 8
execute on passengers run kill @s
tp @s ~ -1000 ~
kill @s
