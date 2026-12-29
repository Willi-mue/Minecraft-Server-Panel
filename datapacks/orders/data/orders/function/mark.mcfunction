# The marker stands for the barrel and knows who opened it last
execute unless entity @e[type=minecraft:marker, tag=orders.barrel, distance=..0.1] run summon minecraft:marker ~ ~ ~ {Tags: ["orders.barrel"]}
data modify entity @n[type=minecraft:marker, tag=orders.barrel, distance=..0.1] data.name set from storage orders:data me.name
