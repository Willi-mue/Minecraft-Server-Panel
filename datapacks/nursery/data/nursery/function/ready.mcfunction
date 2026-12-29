# Has been lying for 5 seconds, on land, and is not there for show
execute store result score #age nursery.tmp run data get entity @s Age
execute if score #age nursery.tmp matches 100.. if data entity @s {OnGround: 1b} unless data entity @s {PickupDelay: 32767s} unless block ~ ~ ~ minecraft:water run tag @s add nursery.ready
