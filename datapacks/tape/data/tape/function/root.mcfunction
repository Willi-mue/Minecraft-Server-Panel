# #r = whole square root of #n (Newton, from above)
scoreboard players operation #q tape.tmp = #n tape.tmp
scoreboard players operation #q tape.tmp /= #r tape.tmp
scoreboard players operation #q tape.tmp += #r tape.tmp
scoreboard players operation #q tape.tmp /= #2 tape.tmp
execute if score #q tape.tmp >= #r tape.tmp run return 0
scoreboard players operation #r tape.tmp = #q tape.tmp
function tape:root
