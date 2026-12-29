# Every 5 seconds, only for troughs in loaded chunks
schedule function trough:check 5s
execute store result score #now trough.tmp run time query gametime
execute as @e[type=minecraft:marker, tag=trough.trough] at @s if loaded ~ ~ ~ run function trough:trough
