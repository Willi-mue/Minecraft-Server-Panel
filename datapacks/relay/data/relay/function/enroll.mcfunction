# As and at a new participant. Going up closes an open container, its loose items return to the
# inventory; only then relay:stow puts everything away
execute if data entity @s {Health: 0.0f} run return 0
execute unless score @s relay.id matches 1.. run function relay:number
scoreboard players set @s relay.mode 0
execute if entity @s[gamemode=adventure] run scoreboard players set @s relay.mode 1
tag @s add relay.in
tag @s add relay.w
tag @s add relay.new
scoreboard players set @s relay.wait 3
ride @s dismount
gamemode spectator @s
tp @s ~ ~32 ~
