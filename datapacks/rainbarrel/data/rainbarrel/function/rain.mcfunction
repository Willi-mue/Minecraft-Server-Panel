# Every minute: one step more in each cauldron it rains into (nothing above it, glass and leaves count)
schedule function rainbarrel:rain 60s
execute as @e[type=minecraft:marker, tag=rainbarrel.cauldron] at @s if entity @a[distance=..128] if predicate rainbarrel:rain positioned over motion_blocking if entity @s[distance=..0.6] at @s run function rainbarrel:fill
