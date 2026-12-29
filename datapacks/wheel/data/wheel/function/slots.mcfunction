# #n events in a row, from #r on
function wheel:lookup
data modify storage wheel:tmp slots append from storage wheel:tmp e
function wheel:next_slot
scoreboard players remove #n wheel.tmp 1
execute if score #n wheel.tmp matches 1.. run function wheel:slots
