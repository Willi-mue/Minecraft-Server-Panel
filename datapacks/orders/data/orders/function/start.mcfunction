# A new week. The amount fits the players of the last one (or those online now): 2 to 8
execute store result score #n orders.state run data get storage orders:data players
execute store result score #online orders.state if entity @a
scoreboard players operation #n orders.state > #online orders.state
execute if score #n orders.state matches ..1 run scoreboard players set #n orders.state 2
execute if score #n orders.state matches 9.. run scoreboard players set #n orders.state 8
scoreboard players add #week orders.state 1
scoreboard players set #on orders.state 1
scoreboard players set #sum orders.state 0
scoreboard players operation #days orders.state = #len orders.state
scoreboard players reset * orders.sum
scoreboard players reset * orders.play
scoreboard players reset * orders.in
data modify storage orders:data players set value []
# Any goal but the last one
data modify storage orders:data pool set from storage orders:data overworld
execute if score #nether orders.state matches 1 run data modify storage orders:data pool append from storage orders:data nether[]
execute if score #end orders.state matches 1 run data modify storage orders:data pool append from storage orders:data end[]
execute if data storage orders:data goal run function orders:not_again with storage orders:data goal
execute store result score #max orders.state run data get storage orders:data pool
execute store result storage orders:data pick.max int 1 run scoreboard players remove #max orders.state 1
function orders:pick with storage orders:data pick
execute store result score #goal orders.state run data get storage orders:data goal.each
scoreboard players operation #goal orders.state *= #n orders.state
