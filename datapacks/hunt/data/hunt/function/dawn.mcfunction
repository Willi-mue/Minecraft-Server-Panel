scoreboard players remove #days hunt.state 1
execute if score #days hunt.state matches 1.. run function hunt:title
execute if score #days hunt.state matches 1.. run return 0
execute if score #top hunt.state matches 3.. if data storage hunt:data leader run function hunt:win with storage hunt:data
execute unless score #top hunt.state matches 3.. run function hunt:nobody
function hunt:start
