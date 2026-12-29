# As the marker of a trough: gone with its barrel, idle without a player near
execute unless function trough:named run return run kill @s
execute unless entity @a[gamemode=!spectator, distance=..64] run return 0
function trough:kind {type: "minecraft:cow", food: "minecraft:cow_food"}
function trough:kind {type: "minecraft:mooshroom", food: "minecraft:cow_food"}
function trough:kind {type: "minecraft:sheep", food: "minecraft:sheep_food"}
function trough:kind {type: "minecraft:pig", food: "minecraft:pig_food"}
function trough:kind {type: "minecraft:chicken", food: "minecraft:chicken_food"}
function trough:kind {type: "minecraft:rabbit", food: "minecraft:rabbit_food"}
function trough:kind {type: "minecraft:goat", food: "minecraft:goat_food"}
