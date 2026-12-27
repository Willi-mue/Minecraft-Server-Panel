# As and at the old runner. The items were copied in this tick (relay:playing)
execute if entity @s[gamemode=spectator] run function relay:collect {to: "body"}
clear @s
experience set @s 0 levels
experience set @s 0 points
effect clear @s
tag @s remove relay.run
tag @s remove relay.food
tag @s add relay.w
