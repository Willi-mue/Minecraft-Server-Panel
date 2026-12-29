# This elite's bossbar, else a free one. shortcut: 5 bars, a sixth elite fighting at the same time has none
scoreboard players set #s elite.state 0
execute if score #own1 elite.state = @s elite.id run scoreboard players set #s elite.state 1
execute if score #own2 elite.state = @s elite.id run scoreboard players set #s elite.state 2
execute if score #own3 elite.state = @s elite.id run scoreboard players set #s elite.state 3
execute if score #own4 elite.state = @s elite.id run scoreboard players set #s elite.state 4
execute if score #own5 elite.state = @s elite.id run scoreboard players set #s elite.state 5
execute if score #s elite.state matches 0 if score #own1 elite.state matches 0 run scoreboard players set #s elite.state 1
execute if score #s elite.state matches 0 if score #own2 elite.state matches 0 run scoreboard players set #s elite.state 2
execute if score #s elite.state matches 0 if score #own3 elite.state matches 0 run scoreboard players set #s elite.state 3
execute if score #s elite.state matches 0 if score #own4 elite.state matches 0 run scoreboard players set #s elite.state 4
execute if score #s elite.state matches 0 if score #own5 elite.state matches 0 run scoreboard players set #s elite.state 5
execute if score #s elite.state matches 0 run return 0
execute store result storage elite:tmp s int 1 run scoreboard players get #s elite.state
function elite:bar/show with storage elite:tmp
