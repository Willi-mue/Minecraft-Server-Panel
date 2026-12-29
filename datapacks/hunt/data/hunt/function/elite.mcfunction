# Reward of the advancement, as the killer of an elite mob (tag elite.mob, pack `elite`). It has one
# criterion per mob: the wanted type counts 5, 4 here and 1 like every kill
scoreboard players set #elite hunt.state 0
execute if data storage hunt:data mob run function hunt:elite_check with storage hunt:data
advancement revoke @s only hunt:elite
execute if score #elite hunt.state matches 0 run return 0
scoreboard players set #add hunt.state 4
function hunt:gain
