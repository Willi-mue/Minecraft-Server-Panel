# Somebody died since the last tick; deaths before the start, in a pause or after the end are forgotten
execute store result score #active lives.tmp run function lives:active
execute if score #active lives.tmp matches 1 as @a[scores={lives.died=1..}] run function lives:died
scoreboard players set @a lives.died 0
