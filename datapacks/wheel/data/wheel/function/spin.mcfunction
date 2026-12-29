# The wheel starts to turn (also from the menu)
function wheel:rewind
function wheel:end
# One that still turns starts afresh
kill @e[tag=wheel.part]
scoreboard players set #spin wheel.tmp 1
