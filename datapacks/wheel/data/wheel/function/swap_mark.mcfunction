scoreboard players add #n wheel.tmp 1
scoreboard players operation @s wheel.tmp = #n wheel.tmp
summon minecraft:marker ~ ~ ~ {Tags: ["wheel.place", "wheel.new"]}
tp @n[type=minecraft:marker, tag=wheel.new] ~ ~ ~ ~ ~
scoreboard players operation @n[type=minecraft:marker, tag=wheel.new] wheel.tmp = #n wheel.tmp
tag @e[type=minecraft:marker, tag=wheel.new] remove wheel.new
