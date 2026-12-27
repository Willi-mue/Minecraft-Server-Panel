# As a player whose slot went from O to N while somebody else made it C in the same tick
data remove storage onebag:t O.Slot
data remove storage onebag:t N.Slot
execute store result score #n onebag.t run data get storage onebag:t O.count
execute store result score #m onebag.t run data get storage onebag:t N.count
data remove storage onebag:t O.count
data remove storage onebag:t N.count
scoreboard players operation #lost onebag.t = #n onebag.t
scoreboard players operation #won onebag.t = #m onebag.t
# The same item: only the difference counts
data modify storage onebag:t x set from storage onebag:t N
execute store success score #other onebag.t run data modify storage onebag:t x set from storage onebag:t O
execute if score #other onebag.t matches 0 run scoreboard players operation #lost onebag.t -= #m onebag.t
execute if score #other onebag.t matches 0 run scoreboard players operation #won onebag.t -= #n onebag.t
# Both changed the item itself (two players mine with the pickaxe): the first change stays
scoreboard players set #own onebag.t 1
scoreboard players set #theirs onebag.t 1
data modify storage onebag:t x set from storage onebag:t O.id
execute if data storage onebag:t O.id if data storage onebag:t N.id store success score #own onebag.t run data modify storage onebag:t x set from storage onebag:t N.id
data modify storage onebag:t x set from storage onebag:t O.id
execute if data storage onebag:t O.id if data storage onebag:t C.id store success score #theirs onebag.t run data modify storage onebag:t x set from storage onebag:t C.id
execute if score #other onebag.t matches 1 if score #own onebag.t matches 0 if score #theirs onebag.t matches 0 if score #m onebag.t = #n onebag.t run return 0
# k links the loss and the gain of one changed item
scoreboard players add #k onebag.t 1
execute if score #lost onebag.t matches 1.. run data modify storage onebag:t D append value {}
execute if score #lost onebag.t matches 1.. run data modify storage onebag:t D[-1].i set from storage onebag:t O
execute if score #lost onebag.t matches 1.. run data modify storage onebag:t D[-1].s set from storage onebag:t slot
execute if score #lost onebag.t matches 1.. store result storage onebag:t D[-1].n int 1 run scoreboard players get #lost onebag.t
execute if score #lost onebag.t matches 1.. store result storage onebag:t D[-1].k int 1 run scoreboard players get #k onebag.t
execute unless score #won onebag.t matches 1.. run return 0
data modify storage onebag:t G append value {}
data modify storage onebag:t G[-1].i set from storage onebag:t N
execute store result storage onebag:t G[-1].n int 1 run scoreboard players get #won onebag.t
execute store result storage onebag:t G[-1].who int 1 run scoreboard players get @s onebag.id
execute if score #other onebag.t matches 1 if score #own onebag.t matches 0 store result storage onebag:t G[-1].k int 1 run scoreboard players get #k onebag.t
