# spreadplayers avoids liquids, fire and places without room
$execute store success score #ok wheel.tmp run spreadplayers ~ ~ 0 10 under $(y) false @s
execute if score #ok wheel.tmp matches 0 at @s run function wheel:vanish
