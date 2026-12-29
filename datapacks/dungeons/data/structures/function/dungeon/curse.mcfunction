# As a player without the armour the dungeon asks for: half a heart a second, past armour, until they leave
$title @s actionbar {"text":"Fluch des Dungeons! Hier brauchst du: $(armor)","color":"red"}
effect give @s minecraft:slowness 3 1 true
effect give @s minecraft:weakness 3 1 true
damage @s 1 minecraft:magic
