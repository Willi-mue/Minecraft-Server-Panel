# As a player who killed the wanted mob since the last tick
scoreboard players operation #add hunt.state = @s hunt.kills
scoreboard players operation #add hunt.state -= @s hunt.seen
scoreboard players operation @s hunt.seen = @s hunt.kills
function hunt:gain
