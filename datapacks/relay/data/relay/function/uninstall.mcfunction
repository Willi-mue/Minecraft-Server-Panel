function relay:stop
execute as @a[tag=relay.in] at @s run function relay:release
execute store result score #n relay.tmp run data get storage relay:bag own
execute store result score #t relay.tmp run data get storage relay:bag due
scoreboard players operation #n relay.tmp += #t relay.tmp
# Never throw away belongings of players who are offline (or on the death screen)
execute if score #n relay.tmp matches 1.. run return run tellraw @s "Relay: stopped, but some players still have to get their game mode or items back. Leave the pack on until they have been online, then run this again."
scoreboard objectives remove relay.id
scoreboard objectives remove relay.turn
scoreboard objectives remove relay.mode
scoreboard objectives remove relay.wait
scoreboard objectives remove relay.set
scoreboard objectives remove relay.tmp
data remove storage relay:bag body
data remove storage relay:bag safe
data remove storage relay:bag rest
data remove storage relay:bag own
data remove storage relay:bag due
bossbar remove relay:turn
tellraw @s "Relay: everything removed. You can switch the pack off now."
