# As and at the marker. Not a path any more = dug up or hoed meanwhile, then it stays that way
$execute if block ~ ~ ~ minecraft:dirt_path run setblock ~ ~ ~ minecraft:farmland[moisture=$(moisture)] strict
kill @s
