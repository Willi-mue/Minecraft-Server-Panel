scoreboard players operation @s wheel.x -= #x wheel.tmp
scoreboard players operation @s wheel.x *= @s wheel.x
scoreboard players operation @s wheel.z -= #z wheel.tmp
scoreboard players operation @s wheel.z *= @s wheel.z
scoreboard players operation #c wheel.tmp = @s wheel.x
scoreboard players operation #c wheel.tmp += @s wheel.z
