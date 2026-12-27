# As a player: 1 = on the death screen. Items given now would be lost with the respawn
execute if data entity @s {Health: 0.0f} run return 1
return 0
