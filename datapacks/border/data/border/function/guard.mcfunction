# Whoever is outside (a bed far away, back from the End, joined late) comes back to the start; the End is free
$execute in minecraft:overworld as @a[distance=0.., gamemode=!spectator] unless entity @s[x=$(x), y=-10000, z=$(z), dx=$(d), dy=20000, dz=$(d)] run function border:home with storage border:tmp pos
$execute in minecraft:the_nether as @a[distance=0.., gamemode=!spectator] unless entity @s[x=$(nx), y=-10000, z=$(nz), dx=$(d), dy=20000, dz=$(d)] run function border:home with storage border:tmp pos
