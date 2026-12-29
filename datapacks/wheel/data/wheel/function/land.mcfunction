# Event #r happens
scoreboard players set #spin wheel.tmp 0
kill @e[tag=wheel.part]
function wheel:end
scoreboard players operation #last wheel.tmp = #r wheel.tmp
function wheel:lookup
data modify storage wheel:tmp now set from storage wheel:tmp e
title @a times 5 60 15
function wheel:happen with storage wheel:tmp now
