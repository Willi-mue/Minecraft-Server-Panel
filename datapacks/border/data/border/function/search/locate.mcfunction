# As a new item display next to a player: a treasure map tells where the stronghold is (/locate only gives
# the distance to commands)
$execute in minecraft:overworld positioned $(x) 64 $(z) run loot replace entity @s contents loot border:stronghold
data modify storage border:tmp map set from entity @s item.components."minecraft:map_decorations"."+"
kill @s
