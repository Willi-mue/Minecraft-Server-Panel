# A new round: a random mob, never the one of the last round
scoreboard players add #round hunt.wins 1
scoreboard players set #days hunt.state 3
scoreboard players set #top hunt.state 0
scoreboard players reset * hunt.points
scoreboard players reset * hunt.seen
scoreboard players reset * hunt.lead
data remove storage hunt:data leader
data modify storage hunt:data pool set from storage hunt:data overworld
execute if score #nether hunt.state matches 1 run data modify storage hunt:data pool append from storage hunt:data nether[]
execute if score #end hunt.state matches 1 run data modify storage hunt:data pool append from storage hunt:data end[]
execute if data storage hunt:data mob run function hunt:not_again with storage hunt:data
execute store result score #n hunt.state run data get storage hunt:data pool
execute store result storage hunt:data max int 1 run scoreboard players remove #n hunt.state 1
function hunt:pick with storage hunt:data
function hunt:begin with storage hunt:data
