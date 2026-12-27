# v = an item somewhere. Is it the item of the debt? 1 = yes: #r is paid as far as possible, #v items stay
execute store result score #v onebag.t run data get storage onebag:t v.count
data remove storage onebag:t v.count
data remove storage onebag:t v.Slot
execute store success score #x onebag.t run data modify storage onebag:t v set from storage onebag:t d.i
execute if score #x onebag.t matches 1 run return 0
execute if score #r onebag.t matches ..0 run return 0
scoreboard players operation #take onebag.t = #r onebag.t
scoreboard players operation #take onebag.t < #v onebag.t
scoreboard players operation #r onebag.t -= #take onebag.t
scoreboard players operation #v onebag.t -= #take onebag.t
return 1
