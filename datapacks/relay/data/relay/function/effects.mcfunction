# relay:tmp fx = active effects, one after the other (whole seconds)
execute unless data storage relay:tmp fx[0] run return 0
data modify storage relay:tmp f set value {amplifier: 0b}
data modify storage relay:tmp f merge from storage relay:tmp fx[0]
execute store result score #t relay.tmp store result storage relay:tmp f.sec int 0.05 run data get storage relay:tmp f.duration
execute if score #t relay.tmp matches -1 run data modify storage relay:tmp f.sec set value "infinite"
execute unless score #t relay.tmp matches 0..19 run function relay:effect with storage relay:tmp f
data remove storage relay:tmp fx[0]
function relay:effects
