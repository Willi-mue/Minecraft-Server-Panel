tag @s add timber.seen
data modify storage timber:run id set from entity @s Item.id
summon minecraft:marker ~ ~ ~ {Tags: ["timber.new"]}
