# No damage outside: whoever respawns or joins far away is brought back alive (guard)
$execute in minecraft:overworld run worldborder center $(x) $(z)
$execute in minecraft:the_nether run worldborder center $(nx) $(nz)
execute in minecraft:overworld run worldborder damage amount 0
execute in minecraft:the_nether run worldborder damage amount 0
execute in minecraft:overworld run worldborder set 16
execute in minecraft:the_nether run worldborder set 16
