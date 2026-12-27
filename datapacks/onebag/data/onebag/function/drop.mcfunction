# What is left of G goes to the feet of the player who got it (they pick it up again if there is room)
data modify storage onebag:t g set from storage onebag:t G[0]
data remove storage onebag:t G[0]
execute store result score #who onebag.t run data get storage onebag:t g.who
data modify storage onebag:t g.i.count set from storage onebag:t g.n
execute as @a if score @s onebag.id = #who onebag.t at @s run function onebag:drop_one
execute if data storage onebag:t G[0] run function onebag:drop
