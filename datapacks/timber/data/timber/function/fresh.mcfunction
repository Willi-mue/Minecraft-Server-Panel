# As an item: dropped by a broken block within the last 2 ticks, and not the start of another tree
execute if entity @s[tag=timber.seen] run return 0
execute store result score #age timber.tmp run data get entity @s Age
execute store result score #delay timber.tmp run data get entity @s PickupDelay
execute if score #age timber.tmp matches 0..2 if score #delay timber.tmp matches ..10 run tag @s add timber.fresh
