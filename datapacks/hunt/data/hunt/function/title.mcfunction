# Title of the list: the mob (each client translates it) and the days left
execute store result storage hunt:data days int 1 run scoreboard players get #days hunt.state
function hunt:title_set with storage hunt:data
