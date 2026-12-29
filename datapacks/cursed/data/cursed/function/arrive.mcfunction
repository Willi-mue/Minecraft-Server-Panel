tag @s remove cursed.new
function server:cursed/mob
particle minecraft:large_smoke ~ ~0.8 ~ 0.3 0.5 0.3 0.02 20
# Spiders leave players alone in the light unless they were hit
execute if entity @s[type=minecraft:spider] run damage @s 0.01 minecraft:player_attack by @p[distance=..16]
execute if entity @s[type=minecraft:cave_spider] run damage @s 0.01 minecraft:player_attack by @p[distance=..16]
